"""
自定义百川模型包装器，修复usage字段缺失的问题
"""
from langchain_community.chat_models import ChatBaichuan


class CustomChatBaichuan(ChatBaichuan):
    """修复百川API响应格式问题的自定义包装器"""
    
    def _create_chat_result(self, response):
        """重写此方法以处理缺少usage字段的情况"""
        # 如果响应中有usage字段，直接调用父类方法
        if "usage" in response:
            return super()._create_chat_result(response)
        
        # 如果没有usage字段，添加默认值
        response["usage"] = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0
        }
        
        return super()._create_chat_result(response)
