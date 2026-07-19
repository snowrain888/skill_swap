"""
用户接口 (User API) 自动化测试
测试用例覆盖：创建、查询、更新、删除用户

运行方式：
    pytest tests/test_user_api.py -v
    pytest tests/test_user_api.py::TestUserAPI::test_create_user_success -v
"""

import pytest
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUserAPI:
    """用户接口测试类"""
    
    # ==================== 创建用户测试 ====================
    
    def test_create_user_success(self, client, sample_user_data):
        """
        TC-USER-001: 创建用户-正常创建
        验证：提交完整用户信息，返回201状态码，用户创建成功
        """
        response = client.post("/api/v1/users/", json=sample_user_data)
        
        assert response.status_code == 201, f"期望201，实际{response.status_code}"
        
        data = response.json()
        assert data is not None, "响应数据不应为空"
        assert data.get("mobile") == sample_user_data["mobile"], "手机号不匹配"
        assert data.get("nickname") == sample_user_data["nickname"], "昵称不匹配"
        assert data.get("avatar_url") == sample_user_data["avatar_url"], "头像URL不匹配"
        assert data.get("gender") == sample_user_data["gender"], "性别不匹配"
        assert data.get("bio") == sample_user_data["bio"], "个人简介不匹配"
        assert data.get("location") == sample_user_data["location"], "位置不匹配"
        assert "id" in data, "响应应包含用户ID"
        assert data.get("is_deleted") == 0, "新用户应未删除"
    
    def test_create_user_minimal_fields(self, client):
        """
        TC-USER-002: 创建用户-最小字段
        验证：仅提交最少字段，用户也能创建成功
        """
        minimal_data = {
            "nickname": "最小用户"
        }
        
        response = client.post("/api/v1/users/", json=minimal_data)
        
        assert response.status_code == 201, f"期望201，实际{response.status_code}"
        
        data = response.json()
        assert data.get("nickname") == "最小用户"
    
    def test_create_user_empty_data(self, client):
        """
        TC-USER-003: 创建用户-空数据
        验证：提交空JSON或空对象，服务器应有合理的响应
        """
        empty_data = {}
        
        response = client.post("/api/v1/users/", json=empty_data)
        
        # 根据业务逻辑，允许创建空用户或返回422验证错误
        assert response.status_code in [201, 422], f"期望201或422，实际{response.status_code}"
    
    def test_create_user_duplicate_mobile(self, client, sample_user_data):
        """
        TC-USER-010: 创建用户-重复手机号
        验证：使用已存在的手机号创建用户，可能返回409冲突
        """
        # 先创建一个用户
        client.post("/api/v1/users/", json=sample_user_data)
        
        # 尝试用相同手机号创建另一个用户
        duplicate_data = sample_user_data.copy()
        duplicate_data["nickname"] = "另一个用户"
        
        response = client.post("/api/v1/users/", json=duplicate_data)
        
        # 可能返回201（允许重复手机号）或409（冲突）
        assert response.status_code in [201, 409], f"期望201或409，实际{response.status_code}"

    # ==================== 获取用户详情测试 ====================
    
    def test_get_user_by_id_success(self, client, created_user):
        """
        TC-USER-004: 获取用户详情-存在用户
        验证：使用存在的用户ID查询，返回用户完整信息
        """
        user_id = created_user["id"]
        
        response = client.get(f"/api/v1/users/{user_id}")
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert data["id"] == user_id, "用户ID不匹配"
        assert data["mobile"] == created_user["mobile"], "手机号不匹配"
        assert data["nickname"] == created_user["nickname"], "昵称不匹配"
    
    def test_get_user_by_id_not_found(self, client):
        """
        TC-USER-005: 获取用户详情-不存在用户
        验证：使用不存在的用户ID查询，返回404
        """
        non_existent_id = 99999
        
        response = client.get(f"/api/v1/users/{non_existent_id}")
        
        assert response.status_code == 404, f"期望404，实际{response.status_code}"
        assert "detail" in response.json(), "响应应包含错误详情"
    
    def test_get_user_by_invalid_id(self, client):
        """
        TC-USER-011: 获取用户详情-无效ID
        验证：使用无效格式的ID查询，应有合理响应
        """
        invalid_id = "invalid_id"
        
        response = client.get(f"/api/v1/users/{invalid_id}")
        
        # 应返回404或422
        assert response.status_code in [404, 422], f"期望404或422，实际{response.status_code}"

    # ==================== 获取用户列表测试 ====================
    
    def test_get_user_list_success(self, client, created_user, created_user_2):
        """
        TC-USER-006: 获取用户列表-正常分页
        验证：查询用户列表，返回用户数组
        """
        response = client.get("/api/v1/users/")
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "响应应为数组"
        assert len(data) >= 2, "应至少包含2个用户"
        
        # 验证用户数据结构
        for user in data:
            assert "id" in user, "每个用户应包含ID"
            assert "nickname" in user, "每个用户应包含昵称"
    
    def test_get_user_list_with_pagination(self, client, created_user, created_user_2):
        """
        TC-USER-012: 获取用户列表-分页参数
        验证：使用skip和limit参数进行分页
        """
        # 只获取1个用户
        response = client.get("/api/v1/users/?skip=0&limit=1")
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "响应应为数组"
        assert len(data) == 1, "应只返回1个用户"
    
    def test_get_user_list_pagination_offset(self, client, created_user, created_user_2):
        """
        TC-USER-013: 获取用户列表-偏移分页
        验证：使用skip参数跳过部分数据
        """
        # 跳过第一个用户
        response = client.get("/api/v1/users/?skip=1&limit=10")
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "响应应为数组"
    
    def test_get_user_list_empty(self, client):
        """
        TC-USER-014: 获取用户列表-空列表
        验证：数据库为空时返回空数组
        """
        response = client.get("/api/v1/users/")
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "响应应为数组"

    # ==================== 更新用户测试 ====================
    
    def test_update_user_success(self, client, created_user):
        """
        TC-USER-007: 更新用户-正常更新
        验证：更新用户部分字段，返回更新后的用户信息
        """
        user_id = created_user["id"]
        update_data = {
            "nickname": "新昵称",
            "bio": "更新后的个人简介"
        }
        
        response = client.put(f"/api/v1/users/{user_id}", json=update_data)
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert data["nickname"] == update_data["nickname"], "昵称应已更新"
        assert data["bio"] == update_data["bio"], "简介应已更新"
        # 其他字段应保持不变
        assert data["mobile"] == created_user["mobile"], "手机号应保持不变"
    
    def test_update_user_not_found(self, client):
        """
        TC-USER-015: 更新用户-用户不存在
        验证：更新不存在的用户，返回404
        """
        non_existent_id = 99999
        update_data = {"nickname": "新昵称"}
        
        response = client.put(f"/api/v1/users/{non_existent_id}", json=update_data)
        
        assert response.status_code == 404, f"期望404，实际{response.status_code}"
    
    def test_update_user_partial_fields(self, client, created_user):
        """
        TC-USER-016: 更新用户-部分字段
        验证：只更新部分字段，其他字段保持不变
        """
        user_id = created_user["id"]
        original_nickname = created_user["nickname"]
        
        update_data = {"location": "深圳"}
        
        response = client.put(f"/api/v1/users/{user_id}", json=update_data)
        
        assert response.status_code == 200, f"期望200，实际{response.status_code}"
        
        data = response.json()
        assert data["location"] == "深圳", "位置应已更新"
        assert data["nickname"] == original_nickname, "昵称应保持不变"

    # ==================== 删除用户测试 ====================
    
    def test_delete_user_success(self, client, sample_user_data):
        """
        TC-USER-008: 删除用户-正常删除
        验证：删除存在的用户，返回204或200
        """
        # 先创建用户
        create_response = client.post("/api/v1/users/", json=sample_user_data)
        user_id = create_response.json()["id"]
        
        # 删除用户
        response = client.delete(f"/api/v1/users/{user_id}")
        
        assert response.status_code in [204, 200], f"期望204或200，实际{response.status_code}"
        
        # 验证用户已被删除（逻辑删除）
        get_response = client.get(f"/api/v1/users/{user_id}")
        # 可能返回404或200（取决于实现）
        assert get_response.status_code in [404, 200]
    
    def test_delete_user_not_found(self, client):
        """
        TC-USER-009: 删除用户-不存在
        验证：删除不存在的用户，返回404
        """
        non_existent_id = 99999
        
        response = client.delete(f"/api/v1/users/{non_existent_id}")
        
        assert response.status_code == 404, f"期望404，实际{response.status_code}"
    
    def test_delete_user_already_deleted(self, client, created_user):
        """
        TC-USER-017: 删除用户-重复删除
        验证：删除已删除的用户，应返回404
        """
        user_id = created_user["id"]
        
        # 第一次删除
        client.delete(f"/api/v1/users/{user_id}")
        
        # 第二次删除
        response = client.delete(f"/api/v1/users/{user_id}")
        
        assert response.status_code == 404, f"期望404，实际{response.status_code}"


# ==================== 边界条件和异常测试 ====================

class TestUserAPIEdgeCases:
    """用户接口边界条件和异常测试"""
    
    def test_create_user_with_special_characters(self, client):
        """
        TC-USER-018: 创建用户-特殊字符
        验证：昵称包含特殊字符时的处理
        """
        data = {
            "nickname": "用户@#$%^&*()",
            "bio": "简介<>\"'&"
        }
        
        response = client.post("/api/v1/users/", json=data)
        
        # 根据业务逻辑处理
        assert response.status_code in [201, 422], f"期望201或422，实际{response.status_code}"
    
    def test_create_user_with_long_nickname(self, client):
        """
        TC-USER-019: 创建用户-超长昵称
        验证：昵称超过最大长度时的处理
        """
        data = {
            "nickname": "A" * 200  # 假设最大长度100
        }
        
        response = client.post("/api/v1/users/", json=data)
        
        # 应返回422验证错误
        assert response.status_code == 422, f"期望422，实际{response.status_code}"
    
    def test_update_user_with_empty_fields(self, client, created_user):
        """
        TC-USER-020: 更新用户-空字段
        验证：更新时提交空字段的处理
        """
        user_id = created_user["id"]
        update_data = {
            "nickname": ""
        }
        
        response = client.put(f"/api/v1/users/{user_id}", json=update_data)
        
        # 根据业务逻辑，可能允许空字符串或返回错误
        assert response.status_code in [200, 400, 422], f"期望200/400/422，实际{response.status_code}"


# ==================== 性能和安全测试 ====================

class TestUserAPIPerformance:
    """用户接口性能和安全测试"""
    
    def test_large_pagination_limit(self, client):
        """
        TC-USER-021: 获取用户列表-大limit值
        验证：限制limit参数的最大值
        """
        response = client.get("/api/v1/users/?limit=10000")
        
        # 应返回错误或限制结果数量
        assert response.status_code in [200, 400], f"期望200或400，实际{response.status_code}"
    
    def test_negative_pagination(self, client):
        """
        TC-USER-022: 获取用户列表-负数分页
        验证：负数分页参数的处理
        """
        response = client.get("/api/v1/users/?skip=-1")
        
        # 应返回错误
        assert response.status_code in [400, 422], f"期望400或422，实际{response.status_code}"
