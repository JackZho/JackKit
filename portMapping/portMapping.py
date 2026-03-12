import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
import ctypes
import os
import re

# ===========================
# 自动管理员权限，保证界面能弹出
# ===========================
def run_as_admin():
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return True
    except:
        pass

    try:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{sys.argv[0]}"', None, 1)
        return True
    except:
        return False

if not ctypes.windll.shell32.IsUserAnAdmin():
    run_as_admin()
    sys.exit()

# ===========================
# 界面样式（固定浅色+清晰配色）
# ===========================
ctk.set_appearance_mode("light")  # 固定浅色，避免看不清
ctk.set_default_color_theme("blue")

# =============================
# 执行命令
# =============================
def run_cmd(cmd):
    result = subprocess.run(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    try:
        stdout = result.stdout.decode("utf-8", errors="ignore")
    except:
        try:
            stdout = result.stdout.decode("gbk", errors="ignore")
        except:
            stdout = result.stdout.decode("latin-1", errors="ignore")
    
    try:
        stderr = result.stderr.decode("utf-8", errors="ignore")
    except:
        try:
            stderr = result.stderr.decode("gbk", errors="ignore")
        except:
            stderr = result.stderr.decode("latin-1", errors="ignore")
    
    return (result.returncode, stdout, stderr)

# =============================
# 全局变量存储映射数据
# =============================
mapping_data = []
selected_indices = set()
filtered_data = []
current_filter_ip = "全部"
current_filter_port = "全部"

# =============================
# 验证是否为有效数字
# =============================
def is_valid_number(s):
    if not s:
        return False
    try:
        int(s)
        return True
    except:
        return False

# =============================
# 验证是否为有效IP
# =============================
def is_valid_ip(ip):
    if not ip:
        return False
    parts = ip.split('.')
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        num = int(part)
        if num < 0 or num > 255:
            return False
    return True

# =============================
# 刷新列表
# =============================
def refresh_list():
    global mapping_data, selected_indices, filtered_data, current_filter_ip, current_filter_port
    mapping_data = []
    selected_indices = set()
    select_all_var.set(False)
    
    for widget in table_frame.winfo_children():
        widget.destroy()
    
    code, out, err = run_cmd("netsh interface portproxy show all")
    lines = out.splitlines()

    for line in lines:
        if "侦听" in line or "ipv4" in line or "---" in line or "地址" in line or line.strip() == "":
            continue
        parts = line.split()
        if len(parts) >= 4:
            listen_addr = parts[0].strip()
            listen_port = parts[1].strip()
            target_ip = parts[2].strip()
            target_port = parts[3].strip()
            
            if is_valid_number(listen_port) and is_valid_ip(target_ip) and is_valid_number(target_port):
                mapping_data.append({
                    "listen_addr": listen_addr,
                    "listen_port": listen_port,
                    "target_ip": target_ip,
                    "target_port": target_port
                })
    
    mapping_data.sort(key=lambda x: int(x['target_port']))
    update_filter_options()
    apply_filter_combined()

# =============================
# 更新筛选下拉框选项
# =============================
def update_filter_options():
    unique_ips = sorted(set(item['target_ip'] for item in mapping_data if is_valid_ip(item['target_ip'])))
    ip_options = ["全部"] + unique_ips
    filter_ip_dropdown.configure(values=ip_options)
    
    valid_ports = [item['target_port'] for item in mapping_data if is_valid_number(item['target_port'])]
    unique_ports = sorted(set(valid_ports), key=lambda x: int(x))
    port_options = ["全部"] + unique_ports
    filter_port_dropdown.configure(values=port_options)

# =============================
# IP筛选回调
# =============================
def on_ip_filter_change(selected_ip):
    global current_filter_ip
    current_filter_ip = selected_ip
    apply_filter_combined()

# =============================
# 端口筛选回调
# =============================
def on_port_filter_change(selected_port):
    global current_filter_port
    current_filter_port = selected_port
    apply_filter_combined()

# =============================
# 应用组合筛选
# =============================
def apply_filter_combined():
    global filtered_data, selected_indices
    selected_indices = set()
    select_all_var.set(False)
    
    for widget in table_frame.winfo_children():
        widget.destroy()
    
    if current_filter_ip == "全部":
        filtered_data = mapping_data.copy()
    else:
        filtered_data = [item for item in mapping_data if item['target_ip'] == current_filter_ip]
    
    if current_filter_port != "全部":
        filtered_data = [item for item in filtered_data if item['target_port'] == current_filter_port]
    
    create_table_rows()

# =============================
# 创建表格行（优化行背景色，提升可读性）
# =============================
def create_table_rows():
    for idx, data in enumerate(filtered_data):
        # 交替行色：浅灰/白色，提升可读性
        row_bg = ("#f0f0f0", "#f0f0f0") if idx % 2 == 0 else ("#ffffff", "#ffffff")
        row_frame = ctk.CTkFrame(table_frame, fg_color=row_bg, corner_radius=4)
        row_frame.pack(fill="x", padx=5, pady=2)
        
        var = ctk.BooleanVar(value=idx in selected_indices)
        checkbox = ctk.CTkCheckBox(
            row_frame, text="", variable=var, width=30,
            command=lambda i=idx, v=var: toggle_selection(i, v)
        )
        checkbox.pack(side="left", padx=(5, 5))
        
        data_label = ctk.CTkLabel(
            row_frame,
            text=f"{data['listen_addr']:<15} {data['listen_port']:<10} {data['target_ip']:<18} {data['target_port']}",
            font=ctk.CTkFont(family="Consolas", size=13),
            text_color="#212529",  # 深灰文字，对比度更高
            anchor="w",
            cursor="hand2"
        )
        data_label.pack(side="left", fill="x", expand=True)
        
        data_label.bind("<Button-1>", lambda e, d=data: fill_entries(d))
        row_frame.bind("<Button-1>", lambda e, d=data: fill_entries(d))

# =============================
# 切换选择
# =============================
def toggle_selection(idx, var):
    if var.get():
        selected_indices.add(idx)
    else:
        selected_indices.discard(idx)

# =============================
# 全选/取消全选
# =============================
def toggle_select_all():
    global selected_indices
    for widget in table_frame.winfo_children():
        widget.destroy()
    
    if select_all_var.get():
        selected_indices = set(range(len(filtered_data)))
    else:
        selected_indices.clear()
    
    create_table_rows()

# =============================
# 填充输入框
# =============================
def fill_entries(data):
    entry_listen.delete(0, "end")
    entry_ip.delete(0, "end")
    entry_port.delete(0, "end")
    
    entry_listen.insert(0, data['listen_port'])
    entry_ip.insert(0, data['target_ip'])
    entry_port.insert(0, data['target_port'])

# =============================
# 添加映射
# =============================
def add_mapping():
    listen_port = entry_listen.get().strip()
    to_ip = entry_ip.get().strip()
    to_port = entry_port.get().strip()
    
    if not all([listen_port, to_ip, to_port]):
        messagebox.showwarning("提示", "请填写完整信息")
        return
    
    if not is_valid_number(listen_port) or not is_valid_number(to_port):
        messagebox.showerror("错误", "端口号必须是数字")
        return
    
    if not is_valid_ip(to_ip):
        messagebox.showerror("错误", "IP地址格式不正确")
        return

    run_cmd(f"netsh interface portproxy delete v4tov4 listenport={listen_port}")
    cmd = f"netsh interface portproxy add v4tov4 listenport={listen_port} connectaddress={to_ip} connectport={to_port}"
    code, out, err = run_cmd(cmd)
    
    if code != 0:
        messagebox.showerror("失败", f"添加映射失败：{err}")
        return
    
    firewall = f'netsh advfirewall firewall add rule name="Port{listen_port}" dir=in action=allow protocol=TCP localport={listen_port}'
    run_cmd(firewall)
    
    verify_code, verify_out, _ = run_cmd("netsh interface portproxy show all")
    if verify_code == 0 and listen_port in verify_out:
        messagebox.showinfo("成功", f"端口映射添加成功\n本地端口: {listen_port} → {to_ip}:{to_port}")
    else:
        messagebox.showerror("失败", "映射添加失败，请检查是否有管理员权限")
    
    refresh_list()

# =============================
# 删除映射
# =============================
def delete_mapping():
    listen_port = entry_listen.get()
    if not listen_port:
        messagebox.showwarning("提示", "请输入要删除的端口")
        return
    run_cmd(f"netsh interface portproxy delete v4tov4 listenport={listen_port}")
    refresh_list()

# =============================
# 批量删除映射
# =============================
def delete_selected():
    if not selected_indices:
        messagebox.showwarning("提示", "请至少选择一个映射")
        return
    
    if not messagebox.askyesno("确认", f"确定要删除选中的 {len(selected_indices)} 个映射吗？"):
        return
    
    for idx in selected_indices:
        if idx < len(filtered_data):
            port = filtered_data[idx]['listen_port']
            run_cmd(f"netsh interface portproxy delete v4tov4 listenport={port}")
    
    messagebox.showinfo("成功", "删除完成")
    refresh_list()

# =============================
# UI 界面（优化配色与可读性）
# =============================
app = ctk.CTk()
app.title("端口映射管理工具")
app.geometry("650x550")
app.minsize(650, 550)

# 标题
title_frame = ctk.CTkFrame(app, fg_color="transparent")
title_frame.pack(pady=15)
ctk.CTkLabel(title_frame, text="Windows 端口映射管理工具", 
             font=ctk.CTkFont(size=22, weight="bold"),
             text_color="#212529").pack()
ctk.CTkLabel(title_frame, text="PortProxy Manager", 
             text_color="#6c757d", font=ctk.CTkFont(size=11)).pack()

# 筛选框
filter_frame = ctk.CTkFrame(app, fg_color="transparent")
filter_frame.pack(pady=5)

ctk.CTkLabel(filter_frame, text="筛选目标IP:", font=ctk.CTkFont(size=13), text_color="#212529").pack(side="left", padx=(0, 8))
filter_ip_dropdown = ctk.CTkComboBox(
    filter_frame,
    values=["全部"],
    command=on_ip_filter_change,
    width=150,
    height=32,
    font=ctk.CTkFont(size=13),
    fg_color="#ffffff",
    border_color="#ced4da"
)
filter_ip_dropdown.pack(side="left", padx=(0, 15))
filter_ip_dropdown.set("全部")

ctk.CTkLabel(filter_frame, text="筛选目标端口:", font=ctk.CTkFont(size=13), text_color="#212529").pack(side="left", padx=(0, 8))
filter_port_dropdown = ctk.CTkComboBox(
    filter_frame,
    values=["全部"],
    command=on_port_filter_change,
    width=120,
    height=32,
    font=ctk.CTkFont(size=13),
    fg_color="#ffffff",
    border_color="#ced4da"
)
filter_port_dropdown.pack(side="left")
filter_port_dropdown.set("全部")

# 表头（优化为浅蓝背景，更醒目）
header_frame = ctk.CTkFrame(app, fg_color="#e9ecef")
header_frame.pack(fill="x", padx=20)

header_inner = ctk.CTkFrame(header_frame, fg_color="transparent")
header_inner.pack(fill="x", pady=10, padx=5)

select_all_var = ctk.BooleanVar()
select_all_cb = ctk.CTkCheckBox(
    header_inner, text="", variable=select_all_var, width=30,
    command=toggle_select_all
)
select_all_cb.pack(side="left", padx=(5, 5))

ctk.CTkLabel(
    header_inner,
    text="监听地址         端口        目标 IP           目标端口",
    font=ctk.CTkFont(family="Consolas", weight="bold", size=13),
    text_color="#212529",
    anchor="w"
).pack(side="left", fill="x", expand=True)

# 表格容器
table_container = ctk.CTkFrame(app, fg_color="#ffffff", border_color="#dee2e6", border_width=1)
table_container.pack(fill="both", expand=True, padx=20, pady=10)

canvas_frame = ctk.CTkScrollableFrame(table_container, fg_color="transparent")
canvas_frame.pack(fill="both", expand=True)
table_frame = canvas_frame

# 输入框（优化边框与背景）
input_frame = ctk.CTkFrame(app, fg_color="transparent")
input_frame.pack(pady=10)
entry_listen = ctk.CTkEntry(input_frame, placeholder_text="本地端口", width=140, height=35,
                            fg_color="#ffffff", border_color="#ced4da")
entry_ip = ctk.CTkEntry(input_frame, placeholder_text="目标 IP", width=160, height=35,
                        fg_color="#ffffff", border_color="#ced4da")
entry_port = ctk.CTkEntry(input_frame, placeholder_text="目标端口", width=140, height=35,
                          fg_color="#ffffff", border_color="#ced4da")
entry_listen.grid(row=0, column=0, padx=8)
entry_ip.grid(row=0, column=1, padx=8)
entry_port.grid(row=0, column=2, padx=8)

# 按钮（终极清晰版：强制清晰字体+更高对比度）
btn_frame = ctk.CTkFrame(app, fg_color="transparent")
btn_frame.pack(pady=15)

# 统一按钮样式：清晰字体 + 白色粗体 + 更大字号
btn_font = ctk.CTkFont(
    family="Microsoft YaHei",  # 用微软雅黑，Windows 自带且清晰
    size=14,                  # 字号稍大
    weight="bold"             # 加粗
)

# 新增映射按钮
ctk.CTkButton(
    btn_frame, 
    text="新增映射", 
    fg_color="#28a745", 
    hover_color="#218838", 
    command=add_mapping, 
    width=140, 
    height=40,
    font=btn_font,
    text_color="#ffffff",    # 纯白文字，最高对比度
    corner_radius=6          # 轻微圆角，更美观
).grid(row=0, column=0, padx=10)

# 删除选中按钮
ctk.CTkButton(
    btn_frame, 
    text="删除选中", 
    fg_color="#dc3545", 
    hover_color="#c82333", 
    command=delete_selected, 
    width=140, 
    height=40,
    font=btn_font,
    text_color="#ffffff",
    corner_radius=6
).grid(row=0, column=1, padx=10)

# 刷新列表按钮
ctk.CTkButton(
    btn_frame, 
    text="刷新列表", 
    fg_color="#007bff", 
    hover_color="#0056b3", 
    command=refresh_list, 
    width=140, 
    height=40,
    font=btn_font,
    text_color="#ffffff",
    corner_radius=6
).grid(row=0, column=2, padx=10)

refresh_list()
app.mainloop()