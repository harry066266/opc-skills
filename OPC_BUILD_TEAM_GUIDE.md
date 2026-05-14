# OPC Build Team 使用指南

## 快速开始

OPC Build Team 已经配置完成，可以通过以下方式使用：

### 方式 1：使用主入口 Skill

```bash
/opc-build-team
```

这会启动完整的 build-product 流程，自动协调所有阶段。

### 方式 2：直接使用子 Skills

根据具体需求，可以直接调用特定阶段的 skill：

```bash
/opc-context-intake    # 需求澄清
/opc-planner          # 规划
/opc-design-context   # 设计上下文
/opc-yapi             # YAPI 集成
/opc-builder          # 实现
/opc-reviewer         # 评审
/opc-reporter         # 报告
```

### 方式 3：使用 Router 自动路由

```bash
/opc-router
```

Router 会分析你的请求，自动决定需要哪些阶段和 skills。

## 使用场景

### 场景 1：完整功能开发

**用户输入**：
```
实现用户登录功能，包括账号密码登录和第三方登录
```

**执行流程**：
1. Router 分析 → 识别为 build 流程
2. IntakePlanner 澄清需求 → 确认第三方登录平台
3. IntakePlanner 制定计划 → 技术方案和任务分解
4. Builder 实现代码 → 编写登录逻辑和测试
5. Reviewer 评审 → 检查安全性和代码质量
6. Reporter 生成报告 → 交付总结

### 场景 2：基于设计稿开发

**用户输入**：
```
根据这个 Figma 实现新的用户中心页面
[附带 Figma URL 或设计图片]
```

**执行流程**：
1. Router 分析 → 识别需要 Design 阶段
2. IntakePlanner 澄清需求
3. DesignBridge 提取设计约束 → 读取 design/design-map.md
4. Builder 实现（严格遵循设计）
5. Reviewer 评审（包括设计还原度）
6. Reporter 生成报告

### 场景 3：YAPI 接口开发

**用户输入**：
```
从 YAPI 生成订单列表接口，并实现前端展示
```

**执行流程**：
1. Router 分析 → 识别需要 YAPI(gen)
2. IntakePlanner 澄清需求
3. InterfaceIntegrator 生成接口代码 → 从 YAPI 生成 TypeScript 类型和请求函数
4. Builder 实现业务逻辑 → 使用生成的接口
5. Reviewer 评审
6. Reporter 生成报告

### 场景 4：后端接口变更

**用户输入**：
```
修改订单详情接口，添加物流信息字段
```

**执行流程**：
1. Router 分析 → 识别需要 YAPI(analyze + sync)
2. IntakePlanner 澄清需求
3. InterfaceIntegrator 分析现有接口 → 确认当前协议
4. Builder 修改后端代码 → 添加字段
5. InterfaceIntegrator 同步回 YAPI → 更新文档
6. Reviewer 评审
7. Reporter 生成报告

## 工作流程图

```
用户请求
    ↓
Router（路由分析）
    ↓
IntakePlanner（需求澄清 + 规划）
    ↓
    ├─→ DesignBridge（设计上下文）？
    │       ↓
    └─→ InterfaceIntegrator（YAPI 集成）？
            ↓
        Builder（实现）
            ↓
        Reviewer（评审）
            ↓
            ├─→ 通过 → Reporter（报告）
            └─→ 不通过 → 回退到 Builder
```

## 关键概念

### Route Contract
每个阶段通过 route contract 交接，包含：
- `intent`: 主意图（build/prd/review 等）
- `phase`: 当前阶段
- `active_chain`: 执行链路
- `required_artifacts`: 依赖的产物
- `clarification_status`: 澄清状态

### 阶段状态
- `intake`: 需求澄清
- `plan`: 规划
- `design`: 设计上下文
- `build`: 实现
- `review`: 评审
- `report`: 报告

### YAPI 场景
- `gen`: 从 YAPI 生成前端接口代码
- `analyze`: 分析后端 Controller 协议
- `sync`: 同步接口变更回 YAPI

## 配置文件

### .claude/settings.json
```json
{
  "skills": {
    "directories": [
      "../skills"
    ]
  },
  "memory": {
    "enabled": true
  }
}
```

### 目录结构
```
opc 3/
├── .claude/
│   └── settings.json
├── skills/
│   ├── opc-build-team/      # 主入口
│   ├── opc-router/          # 路由器
│   ├── opc-context-intake/  # 需求澄清
│   ├── opc-planner/         # 规划
│   ├── opc-design-context/  # 设计上下文
│   ├── opc-yapi/            # YAPI 集成
│   ├── opc-builder/         # 实现
│   ├── opc-reviewer/        # 评审
│   └── opc-reporter/        # 报告
├── playbooks/
│   └── build-product.md     # 流程手册
├── references/
│   ├── route-contract.md    # 路由契约
│   ├── execution-model.md   # 执行模型
│   └── ...
└── design/
    └── design-map.md        # 设计映射（需要时创建）
```

## 常见问题

### Q: 如何跳过某个阶段？
A: 直接调用目标阶段的 skill，例如 `/opc-builder` 直接进入实现阶段。

### Q: 如何查看当前状态？
A: 使用 `/opc-state` 查看当前阶段和状态。

### Q: Review 不通过怎么办？
A: Reviewer 会自动回退到 Builder，修复问题后重新提交。

### Q: 如何添加自定义 skill？
A: 在 `skills/` 目录下创建新的 skill 文件夹，包含 `SKILL.md` 定义文件。

### Q: YAPI 集成需要什么依赖？
A: 需要 YAPI MCP server 或 HTTP fallback，以及 Python 运行时。

## 下一步

1. **测试主流程**：尝试 `/opc-build-team` 并输入一个简单需求
2. **配置设计映射**：如果需要设计支持，创建 `design/design-map.md`
3. **配置 YAPI**：如果需要 YAPI 集成，配置相关 MCP server
4. **自定义 skills**：根据团队需求添加自定义 skills

## 支持

- 查看 playbooks: `playbooks/build-product.md`
- 查看参考文档: `references/`
- 查看 skill 定义: `skills/*/SKILL.md`
