# 🔌 Windows 端口映射管理工具
> Port Mapping Management Tool for Windows

![Platform](https://img.shields.io/badge/Platform-Windows-blue?style=flat-square&logo=windows)
![Python](https://img.shields.io/badge/Python-3.x-green?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## 📖 简介 | Introduction

基于 Windows `netsh interface portproxy` 命令的图形化端口映射管理工具，提供直观的界面来管理本地端口转发规则。

A GUI-based port mapping management tool built on Windows `netsh interface portproxy` command, providing an intuitive interface for managing local port forwarding rules.

---

## ✨ 功能特性 | Features

- ✅ **图形化界面**：基于 CustomTkinter 的现代化 UI 设计
- ✅ **一键添加**：快速创建端口映射规则
- ✅ **批量管理**：支持多选批量删除映射
- ✅ **智能筛选**：按目标 IP 和端口快速筛选
- ✅ **自动防火墙**：添加映射时自动配置防火墙规则
- ✅ **管理员权限**：自动请求管理员权限运行
- ✅ **实时刷新**：即时查看当前所有映射规则
- ✅ **输入验证**：自动验证 IP 地址和端口格式

---

## 🖥️ 系统要求 | Requirements

- **操作系统**：Windows 7 及以上版本
- **权限**：需要管理员权限
- **Python**（仅源码运行）：Python 3.7+

---

## 🚀 快速开始 | Quick Start

### 方式一：直接运行（推荐）

1. 下载 `端口映射管理工具.exe`
2. 右键 → 以管理员身份运行
3. 开始使用

### 方式二：从源码运行

1. 安装依赖：
```bash
pip install customtkinter
```

2. 运行程序：
```bash
python portMapping.py
```

---

## 📘 使用说明 | Usage Guide

### 添加端口映射

1. 在输入框中填写：
   - **本地端口**：本机监听的端口号
   - **目标 IP**：转发到的目标 IP 地址
   - **目标端口**：目标服务器的端口号

2. 点击 **新增映射** 按钮

3. 程序会自动：
   - 创建端口映射规则
   - 添加防火墙入站规则
   - 刷新映射列表

### 删除端口映射

**单个删除**：
1. 在输入框中填写要删除的本地端口
2. 点击列表中的映射项自动填充
3. 点击删除按钮

**批量删除**：
1. 勾选要删除的映射项
2. 点击 **删除选中** 按钮
3. 确认删除操作

### 筛选映射

- **按目标 IP 筛选**：在 IP 下拉框中选择特定 IP
- **按目标端口筛选**：在端口下拉框中选择特定端口
- **组合筛选**：同时使用两个筛选条件

---

## 💡 使用场景 | Use Cases

### 1. 内网服务转发
```
本地端口: 8080 → 目标: 192.168.1.100:80
```
将本机 8080 端口的请求转发到内网服务器的 80 端口

### 2. 多服务统一入口
```
本地端口: 3000 → 目标: 192.168.1.10:3000
本地端口: 3001 → 目标: 192.168.1.11:3000
本地端口: 3002 → 目标: 192.168.1.12:3000
```
通过不同端口访问多个内网服务

### 3. 开发环境端口映射
```
本地端口: 5432 → 目标: 10.0.0.5:5432
```
将本地数据库端口映射到远程开发服务器

---

## ⚙️ 技术实现 | Technical Details

### 核心技术
- **GUI 框架**：CustomTkinter（现代化 Tkinter 主题）
- **系统命令**：Windows netsh interface portproxy
- **权限管理**：ctypes 自动提升管理员权限
- **防火墙配置**：netsh advfirewall firewall

### 命令示例
```bash
# 添加映射
netsh interface portproxy add v4tov4 listenport=8080 connectaddress=192.168.1.100 connectport=80

# 查看映射
netsh interface portproxy show all

# 删除映射
netsh interface portproxy delete v4tov4 listenport=8080

# 添加防火墙规则
netsh advfirewall firewall add rule name="Port8080" dir=in action=allow protocol=TCP localport=8080
```

---

## 🎨 界面预览 | Screenshots

### 主界面
- 清晰的表格展示所有映射规则
- 交替行色提升可读性
- 支持点击行快速填充输入框

### 筛选功能
- 动态生成筛选选项
- 支持 IP 和端口组合筛选
- 实时更新显示结果

---

## ⚠️ 注意事项 | Notes

1. **管理员权限**：必须以管理员身份运行，否则无法修改系统配置
2. **防火墙规则**：添加映射时会自动创建防火墙规则，删除映射不会自动删除防火墙规则
3. **端口占用**：确保本地端口未被其他程序占用
4. **IP 格式**：目标 IP 必须是有效的 IPv4 地址格式
5. **端口范围**：端口号范围为 1-65535

---

## 🐛 常见问题 | FAQ

### Q: 添加映射后无法访问？
A: 检查以下几点：
- 目标服务器是否可达
- 防火墙规则是否生效
- 本地端口是否被占用

### Q: 程序无法启动？
A: 确保：
- 以管理员身份运行
- Windows 系统支持 netsh 命令
- 已安装 Python 依赖（源码运行）

### Q: 如何查看系统原生映射？
A: 在命令提示符（管理员）中运行：
```bash
netsh interface portproxy show all
```

---

## 🔧 开发说明 | Development

### 打包为 EXE
使用 PyInstaller 打包：
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico portMapping.py
```

### 依赖库
```
customtkinter>=5.0.0
```

---

## 📝 更新日志 | Changelog

### v1.0.0
- ✅ 初始版本发布
- ✅ 基础端口映射管理功能
- ✅ 图形化界面
- ✅ 筛选和批量操作

---

## 🤝 贡献 | Contributing

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证 | License

MIT License - 详见 [LICENSE](../LICENSE) 文件

---

## 👤 作者 | Author

**JackZhou**  
GitHub: [@JackZho](https://github.com/JackZho)
