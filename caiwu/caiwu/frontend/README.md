# 财务管理系统前端

基于 Vue3 + Vite + Element Plus 开发的财务管理系统前端。

## 技术栈

- Vue 3.4
- Vite 5.0
- Vue Router 4.2
- Pinia 2.1
- Element Plus 2.5
- Axios 1.6

## 安装依赖

```bash
npm install
```

## 开发运行

```bash
npm run dev
```

应用将在 `http://localhost:3000` 启动。

## 构建生产版本

```bash
npm run build
```

## 预览生产版本

```bash
npm run preview
```

## 项目结构

```
frontend/
├── src/
│   ├── api/          # API请求封装
│   ├── router/        # 路由配置
│   ├── stores/        # Pinia状态管理
│   ├── views/         # 页面组件
│   ├── App.vue        # 根组件
│   ├── main.js        # 入口文件
│   └── style.css      # 全局样式
├── index.html         # HTML模板
├── vite.config.js     # Vite配置
└── package.json       # 项目配置
```

## 开发原则

1. ✅ 不使用页脚显示版权信息
2. ✅ 不使用渐变色，配色高级
3. ✅ 有适当的过渡和点击动画
4. ✅ 避免硬编码无用的简介信息

