# OPC Build Team 快速测试

## 测试目的
验证 OPC Build Team 系统是否正确配置并可用。

## 测试步骤

### 1. 验证 Skills 可用性
```bash
# 在 Claude Code 中输入以下命令查看可用的 skills
/help
```

应该能看到以下 OPC skills：
- `opc-build-team` - 主入口
- `opc-router` - 路由器
- `opc-context-intake` - 需求澄清
- `opc-planner` - 规划
- `opc-builder` - 实现
- `opc-reviewer` - 评审
- `opc-reporter` - 报告

### 2. 测试简单构建流程

**测试用例 1：简单功能实现**
```
输入：实现一个简单的 Hello World 函数
预期：系统会自动执行 intake → plan → build → review → report 流程
```

**测试用例 2：带设计的构建**
```
输入：根据设计稿实现登录页面 [附带设计图片]
预期：系统会插入 design-context 阶段
```

**测试用例 3：YAPI 集成**
```
输入：从 YAPI 生成用户列表接口
预期：系统会插入 yapi(gen) 阶段
```

### 3. 验证配置文件

检查 `.claude/settings.json`：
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

### 4. 验证目录结构

```
opc 3/
├── .claude/
│   └── settings.json ✓
├── skills/
│   ├── opc-build-team/ ✓
│   ├── opc-router/ ✓
│   ├── opc-context-intake/ ✓
│   ├── opc-planner/ ✓
│   ├── opc-design-context/ ✓
│   ├── opc-yapi/ ✓
│   ├── opc-builder/ ✓
│   ├── opc-reviewer/ ✓
│   └── opc-reporter/ ✓
├── playbooks/
│   └── build-product.md ✓
├── references/
│   ├── route-contract.md ✓
│   ├── execution-model.md ✓
│   └── ... ✓
└── team-config.json ✓
```

## 预期结果

1. ✅ 所有 skills 在 Claude Code 中可见
2. ✅ 可以通过 `/opc-build-team` 启动完整流程
3. ✅ Router 能正确分析用户请求并路由到相应阶段
4. ✅ 各阶段能通过 route contract 正确交接

## 故障排查

### 问题 1：Skills 不可见
**解决方案**：
1. 检查 `.claude/settings.json` 中的 skills.directories 路径
2. 确认 skills 目录下每个 skill 都有 SKILL.md 文件
3. 重启 Claude Code 会话

### 问题 2：Router 路由错误
**解决方案**：
1. 检查 `references/route-contract.md` 是否存在
2. 检查 `playbooks/build-product.md` 是否存在
3. 查看 Router 的决策逻辑

### 问题 3：YAPI 集成失败
**解决方案**：
1. 确认 YAPI MCP server 已配置
2. 检查 `references/yapi-integration.md`
3. 使用降级路径（手动实现接口）

## 下一步

测试通过后，可以：
1. 使用真实项目需求测试完整流程
2. 根据团队需求自定义 skills
3. 配置 YAPI 和设计系统集成
4. 添加更多自动化流程
