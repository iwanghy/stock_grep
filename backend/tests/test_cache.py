"""
Cache 模块单元测试
"""
import unittest
import time
from app.utils.cache import Cache


class TestCache(unittest.TestCase):
    """测试缓存功能"""

    def setUp(self):
        """设置测试环境"""
        self.cache = Cache()
        self.cache.clear()  # 清空缓存

    def test_set_and_get(self):
        """测试设置和获取缓存"""
        # 设置缓存
        self.cache.set("test_key", "test_value")

        # 获取缓存
        value = self.cache.get("test_key")
        self.assertEqual(value, "test_value")

    def test_get_nonexistent(self):
        """测试获取不存在的缓存"""
        value = self.cache.get("nonexistent_key")
        self.assertIsNone(value)

    def test_cache_expiry(self):
        """测试缓存过期"""
        # 设置1秒过期的缓存
        self.cache.set("expire_key", "expire_value", ttl=1)

        # 立即获取应该能获取到
        value = self.cache.get("expire_key")
        self.assertEqual(value, "expire_value")

        # 等待2秒后应该过期
        time.sleep(2)
        value = self.cache.get("expire_key")
        self.assertIsNone(value)

    def test_cache_no_expiry(self):
        """测试不过期的缓存"""
        # 设置不过期的缓存
        self.cache.set("no_expire_key", "no_expire_value", ttl=None)

        # 等待后应该还能获取到
        time.sleep(1)
        value = self.cache.get("no_expire_key")
        self.assertEqual(value, "no_expire_value")

    def test_delete(self):
        """测试删除缓存"""
        # 设置缓存
        self.cache.set("delete_key", "delete_value")

        # 删除缓存
        self.cache.delete("delete_key")

        # 应该获取不到
        value = self.cache.get("delete_key")
        self.assertIsNone(value)

    def test_clear(self):
        """测试清空所有缓存"""
        # 设置多个缓存
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        self.cache.set("key3", "value3")

        # 清空缓存
        self.cache.clear()

        # 所有缓存都应该被清空
        self.assertIsNone(self.cache.get("key1"))
        self.assertIsNone(self.cache.get("key2"))
        self.assertIsNone(self.cache.get("key3"))

    def test_update_existing_key(self):
        """测试更新已存在的键"""
        # 设置初始值
        self.cache.set("update_key", "old_value")

        # 更新值
        self.cache.set("update_key", "new_value")

        # 应该获取到新值
        value = self.cache.get("update_key")
        self.assertEqual(value, "new_value")

    def test_complex_data_types(self):
        """测试复杂数据类型"""
        # 测试字典
        dict_value = {"key": "value", "number": 123}
        self.cache.set("dict_key", dict_value)
        self.assertEqual(self.cache.get("dict_key"), dict_value)

        # 测试列表
        list_value = [1, 2, 3, "test"]
        self.cache.set("list_key", list_value)
        self.assertEqual(self.cache.get("list_key"), list_value)

        # 测试数字
        self.cache.set("number_key", 12345)
        self.assertEqual(self.cache.get("number_key"), 12345)


if __name__ == '__main__':
    unittest.main()

