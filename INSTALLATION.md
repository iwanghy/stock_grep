# 安装指南

本文档提供 Windows 系统上安装项目所需环境的详细步骤。

## 一、Python 环境安装（后端）

### 推荐版本
- **Python 3.10** 或 **Python 3.11**

### 安装步骤

1. **下载 Python**
   - 访问 [Python 官网](https://www.python.org/downloads/)
   - 下载 Python 3.10 或 3.11 的 Windows 安装程序

2. **安装 Python**
   - 运行下载的安装程序
   - **重要**：勾选 "Add Python to PATH" 选项
   - 选择 "Install Now" 或自定义安装路径

3. **验证安装**
   打开命令提示符（CMD）或 PowerShell：
   ```bash
   python --version
   # 或
   python3 --version
   ```

4. **安装后端依赖**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

### 使用虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows CMD:
venv\Scripts\activate
# Windows PowerShell:
venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

## 二、Node.js 和 npm 安装（前端）

### 推荐版本
- **Node.js 18.x LTS** 或 **Node.js 20.x LTS**
- npm 会随 Node.js 一起安装

### 方法一：直接安装（推荐）

1. **下载 Node.js**
   - 访问 [Node.js 官网](https://nodejs.org/)
   - 下载 **LTS（长期支持）版本**
   - 选择 Windows Installer (.msi) 64-bit

2. **安装 Node.js**
   - 双击下载的 `.msi` 安装文件
   - 按照安装向导操作
   - **重要**：确保勾选 "Add to PATH" 选项
   - 完成安装

3. **验证安装**
   ```bash
   node --version
   npm --version
   ```

4. **配置 npm 镜像源（国内用户推荐）**
   ```bash
   npm config set registry https://registry.npmmirror.com
   ```

5. **安装前端依赖**
   ```bash
   cd frontend
   npm install
   ```

### 方法二：使用 nvm-windows（管理多个版本）

如果需要管理多个 Node.js 版本：

1. **下载 nvm-windows**
   - 访问 [nvm-windows 发布页面](https://github.com/coreybutler/nvm-windows/releases)
   - 下载 `nvm-setup.exe`

2. **安装并使用**
   ```bash
   # 安装 Node.js 20 LTS
   nvm install 20.11.0
   nvm use 20.11.0

   # 验证
   node --version
   npm --version
   ```

## 三、验证安装

### 检查 Python
```bash
python --version
pip --version
```

### 检查 Node.js 和 npm
```bash
node --version
npm --version
```

## 四、常见问题

### Python 相关问题

**Q: 提示 'python' 不是内部或外部命令**
- A: 安装时未勾选 "Add Python to PATH"，需要重新安装或手动添加环境变量

**Q: pip 安装依赖很慢**
- A: 使用国内镜像源：
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

### Node.js 相关问题

**Q: 提示 'node' 不是内部或外部命令**
- A: 安装时未勾选 "Add to PATH"，需要重新安装或手动添加环境变量

**Q: npm 安装依赖很慢或失败**
- A: 配置国内镜像源：
  ```bash
  npm config set registry https://registry.npmmirror.com
  ```

**Q: npm 权限错误**
- A: 以管理员身份运行命令提示符，或使用 `--force` 参数

**Q: 版本不兼容**
- A: 确保使用推荐的版本，删除 `node_modules` 和 `package-lock.json` 后重新安装

## 五、快速开始

安装完环境后，按照以下步骤启动项目：

### 启动后端
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 启动前端（新开一个终端）
```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 查看应用

