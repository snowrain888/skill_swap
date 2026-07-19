"""
pytest配置文件
提供测试所需的fixtures和配置
"""

import os
import sys
import pytest
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# 将项目根目录添加到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 设置测试环境变量
os.environ["ENVIRONMENT"] = "testing"
os.environ["DATABASE_URL"] = "sqlite:///./test_skill_swap.db"


@pytest.fixture(scope="session")
def test_db_engine():
    """
    创建测试数据库引擎（session级别，所有测试共享）
    使用内存SQLite数据库进行测试
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # 导入所有模型以创建表
    from core.database import Base
    from models.user import User
    from models.skill import Skill
    from models.post import Post
    from models.skill_comment import SkillComment
    from models.skill_like import SkillLike
    from models.message import Message
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # 测试结束后清理
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_db_engine) -> Generator[Session, None, None]:
    """
    创建数据库会话（function级别，每个测试函数独立）
    每个测试函数结束后自动回滚
    """
    TestingSessionLocal = sessionmaker(
        autocommit=False, 
        autoflush=False, 
        bind=test_db_engine
    )
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session):
    """
    创建FastAPI测试客户端
    使用测试数据库会话覆盖应用依赖
    """
    from fastapi.testclient import TestClient
    from app.factory import create_application
    
    # 创建设备
    app = create_application()
    
    # 覆盖数据库依赖
    from core.database import get_db
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    # 清理依赖覆盖
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def sample_user_data():
    """
    示例用户数据
    """
    return {
        "mobile": "13800138000",
        "nickname": "测试用户",
        "avatar_url": "https://example.com/avatar.jpg",
        "gender": 1,
        "bio": "热爱编程，擅长Python开发",
        "location": "北京"
    }


@pytest.fixture(scope="function")
def sample_user_data_2():
    """
    示例用户数据2（用于多用户测试）
    """
    return {
        "mobile": "13900139000",
        "nickname": "第二个用户",
        "avatar_url": "https://example.com/avatar2.jpg",
        "gender": 2,
        "bio": "摄影爱好者",
        "location": "上海"
    }


@pytest.fixture(scope="function")
def created_user(client, sample_user_data):
    """
    创建测试用户并返回用户数据
    """
    response = client.post("/api/v1/users/", json=sample_user_data)
    assert response.status_code == 201
    return response.json()


@pytest.fixture(scope="function")
def created_user_2(client, sample_user_data_2):
    """
    创建第二个测试用户
    """
    response = client.post("/api/v1/users/", json=sample_user_data_2)
    assert response.status_code == 201
    return response.json()


@pytest.fixture(scope="function")
def auth_token(client, created_user):
    """
    获取认证Token（模拟JWT Token返回用户信息）
    注意：此项目中JWT验证可能需要实际的Token，
    这里简化处理直接返回用户ID
    """
    return {"user_id": created_user["id"]}


@pytest.fixture(scope="function")
def sample_skill_data():
    """
    示例技能发布数据
    """
    return {
        "teach_skill": "Python编程",
        "learn_skill": "摄影技巧",
        "content": "本人有5年Python开发经验，精通Web开发和数据分析。想学习摄影，记录生活美好瞬间。",
        "contact_method": "微信: python_test",
        "expected_duration": "长期",
        "location": "线上优先",
        "images": ["https://example.com/skill1.jpg"]
    }


@pytest.fixture(scope="function")
def sample_skill_data_2():
    """
    示例技能发布数据2
    """
    return {
        "teach_skill": "摄影技巧",
        "learn_skill": "Python编程",
        "content": "专业摄影师，擅长人像和风景摄影。想学习编程，自动化处理照片。",
        "contact_method": "邮箱: photo@test.com",
        "expected_duration": "3个月",
        "location": "线下",
        "images": ["https://example.com/skill2.jpg"]
    }


@pytest.fixture(scope="function")
def created_skill(client, created_user, auth_token, sample_skill_data):
    """
    创建测试技能并返回技能数据
    注意：创建技能接口需要认证，这里使用mock方式
    """
    # 模拟用户ID注入（实际项目中需要真实的JWT Token）
    from core.dependencies import container
    
    # 保存原始验证逻辑
    original_verify = None
    if hasattr(container, '_security_manager'):
        original_verify = container._security_manager.verify_jwt_token
        
        def mock_verify(token):
            return {"user_id": created_user["id"]}
        
        container._security_manager.verify_jwt_token = mock_verify
    
    try:
        response = client.post(
            "/api/v1/skills/", 
            json=sample_skill_data,
            headers={"Authorization": "Bearer mock_token_for_test"}
        )
        
        if response.status_code == 201:
            return response.json().get("data", response.json())
        elif response.status_code == 401:
            # 如果需要真实Token，使用直接数据库插入方式创建测试数据
            from models.skill import Skill
            skill = Skill(
                user_id=created_user["id"],
                teach_skill=sample_skill_data["teach_skill"],
                learn_skill=sample_skill_data["learn_skill"],
                content=sample_skill_data["content"],
                contact_method=sample_skill_data.get("contact_method"),
                expected_duration=sample_skill_data.get("expected_duration"),
                location=sample_skill_data.get("location"),
                images=sample_skill_data.get("images", []),
                view_count=0,
                like_count=0,
                comment_count=0
            )
            from core.database import get_db_context
            with get_db_context() as db:
                db.add(skill)
                db.commit()
                db.refresh(skill)
                return {
                    "id": skill.id,
                    "user_id": skill.user_id,
                    "teach_skill": skill.teach_skill,
                    "learn_skill": skill.learn_skill,
                    "content": skill.content
                }
        else:
            pytest.fail(f"创建技能失败: {response.status_code} - {response.text}")
    finally:
        # 恢复原始验证逻辑
        if original_verify:
            container._security_manager.verify_jwt_token = original_verify


# pytest配置钩子
def pytest_configure(config):
    """pytest启动时的配置"""
    config.addinivalue_line(
        "markers", "unit: 单元测试标记"
    )
    config.addinivalue_line(
        "markers", "integration: 集成测试标记"
    )
    config.addinivalue_line(
        "markers", "slow: 慢速测试标记"
    )


def pytest_collection_modifyitems(config, items):
    """修改测试项配置"""
    for item in items:
        # 为所有测试添加基础标记
        item.add_marker(pytest.mark.unit)
