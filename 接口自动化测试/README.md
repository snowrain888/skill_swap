# 技能互换平台 - 接口自动化测试

> 基于 FastAPI + SQLAlchemy 项目的接口自动化测试套件

## 项目概述

本测试项目为**技能互换平台 (Skill Swap Platform)** 提供完整的接口自动化测试解决方案。

### 主要功能

- **用户接口测试**: 用户注册、查询、更新、删除
- **技能接口测试**: 技能发布、查询、更新、删除
- **黑盒功能测试**: 覆盖主要业务流程
- **边界值测试**: 包含各种异常场景

## 文件结构

```
接口自动化测试/
├── README.md                     # 本文件 - 项目说明
├── 接口测试文档.md               # API接口详细文档
├── 测试用例说明.md               # 测试用例详细说明
├── apifox_collection.json       # Apifox/Postman导入文件
├── conftest.py                  # pytest配置和测试fixtures
├── test_user_api.py             # 用户接口测试
├── test_skill_api.py            # 技能接口测试
└── requirements.txt             # 测试依赖
```

## 快速开始

### 1. 环境准备

```bash
# 确保在项目根目录
cd "d:/成果/skill_swap"

# 安装测试依赖
pip install -r 接口自动化测试/requirements.txt
```

### 2. 运行测试

```bash
# 进入测试目录
cd "d:/成果/skill_swap/接口自动化测试"

# 运行所有测试
pytest -v

# 运行特定测试
pytest test_user_api.py -v
pytest test_skill_api.py -v
```

### 3. 查看报告

```bash
# 生成HTML报告
pytest --html=report.html --self-contained-html

# 查看测试覆盖率
pytest --cov=. --cov-report=html
```

## 测试覆盖

### 用户接口 (User API)

| 功能 | 测试用例数 |
|------|-----------|
| 创建用户 | 4个 |
| 查询用户 | 7个 |
| 更新用户 | 4个 |
| 删除用户 | 3个 |
| **小计** | **18个** |

### 技能接口 (Skill API)

| 功能 | 测试用例数 |
|------|-----------|
| 发布技能 | 4个 |
| 查询技能 | 6个 |
| 更新技能 | 3个 |
| 删除技能 | 3个 |
| 业务逻辑 | 4个 |
| **小计** | **20个** |

**总计**: 38+ 个测试用例

## Apifox/Postman 使用

### 导入接口集合

1. 打开 Apifox 或 Postman
2. 选择"导入"功能
3. 选择 `apifox_collection.json` 文件
4. 配置环境变量：
   - `baseUrl`: `http://localhost:8000/api/v1`

### 接口列表

#### 用户接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /users/ | 创建用户 |
| GET | /users/ | 获取用户列表 |
| GET | /users/{id} | 获取用户详情 |
| PUT | /users/{id} | 更新用户 |
| DELETE | /users/{id} | 删除用户 |

#### 技能接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /skills/ | 发布技能（需认证） |
| GET | /skills/ | 获取技能列表 |
| GET | /skills/{id} | 获取技能详情 |
| PUT | /skills/{id} | 更新技能 |
| DELETE | /skills/{id} | 删除技能 |

## 测试用例设计

### 测试用例ID规范

```
TC-{模块}-{序号}
```

示例：
- `TC-USER-001`: 用户模块第1个测试用例
- `TC-SKILL-001`: 技能模块第1个测试用例

### 测试用例分类

| 分类 | 描述 |
|------|------|
| 功能测试 | 验证接口基本功能 |
| 边界测试 | 测试边界值和极端情况 |
| 异常测试 | 测试错误处理 |
| 性能测试 | 测试大数据量场景 |

## 依赖说明

```
pytest>=7.0.0          # Python单元测试框架
pytest-asyncio>=0.21.0 # 异步测试支持
httpx>=0.24.0          # HTTP客户端（FastAPI TestClient依赖）
fastapi>=0.104.0       # FastAPI框架
sqlalchemy>=2.0.0      # ORM框架
```

## 注意事项

1. **不修改源代码**: 本测试项目无需修改原有的API源代码
2. **测试隔离**: 每个测试用例使用独立的数据库会话
3. **数据清理**: 测试结束后自动回滚数据
4. **并发安全**: 测试用例可以单独运行

## 常见问题

### Q: 测试连接数据库失败？

A: 确保设置了环境变量：
```bash
export DATABASE_URL=sqlite:///./test_skill_swap.db
```

### Q: 需要配置JWT Token吗？

A: 大部分功能测试不需要认证。如果需要测试认证接口，请查看 conftest.py 中的认证配置。

### Q: 如何添加新的测试用例？

A: 在对应的测试文件中添加新的测试方法：
```python
def test_new_case(self, client, sample_user_data):
    response = client.post("/api/v1/users/", json=sample_user_data)
    assert response.status_code == 201
```

## 文档列表

| 文档 | 说明 |
|------|------|
| 接口测试文档.md | API接口详细说明，包括请求/响应格式 |
| 测试用例说明.md | 测试用例设计、覆盖范围、执行方法 |
| apifox_collection.json | Apifox/Postman接口集合文件 |

## 联系方式

如有问题，请联系开发团队。

---

**版本**: 1.0.0  
**更新日期**: 2026-05-13
