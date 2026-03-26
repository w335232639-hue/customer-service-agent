#!/usr/bin/env python3
"""
客户服务智能助手 - 技能入口文件

这个文件是技能的主要执行入口，负责处理用户请求，
调用相应的场景配置，生成专业的客户服务回复。
"""

import os
import yaml
import logging
import sys
from pathlib import Path

# 设置系统编码为UTF-8
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('customer-service-agent.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class CustomerServiceAgent:
    """
    客户服务智能助手类

    负责处理各种客户服务场景的请求，
    提供专业、简洁、友好的回复。
    """

    def __init__(self):
        """初始化技能"""
        self.skill_dir = Path(__file__).parent
        self.config = self.load_config()
        self.scenarios = self.load_scenarios()
        logging.info("客户服务智能助手初始化成功")

    def load_config(self):
        """加载技能配置"""
        config_path = self.skill_dir / "config.yaml"
        if not config_path.exists():
            logging.error("配置文件不存在: %s", config_path)
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logging.error("加载配置文件失败: %s", e)
            raise

    def load_scenarios(self):
        """加载场景配置"""
        scenarios_dir = self.skill_dir / "scenarios"
        scenarios = {}
        
        if not scenarios_dir.exists():
            logging.warning("场景配置目录不存在: %s", scenarios_dir)
            return scenarios
        
        for scenario_file in scenarios_dir.glob("*.yaml"):
            scenario_name = scenario_file.stem
            try:
                with open(scenario_file, 'r', encoding='utf-8') as f:
                    scenarios[scenario_name] = yaml.safe_load(f)
                logging.debug("加载场景配置成功: %s", scenario_name)
            except Exception as e:
                logging.error("加载场景配置失败: %s - %s", scenario_name, e)
        
        logging.info("加载场景配置数量: %d", len(scenarios))
        return scenarios

    def analyze_query(self, query):
        """分析用户查询，确定适用场景"""
        logging.info("分析查询: %s", query)
        
        matching_scenarios = []
        for scenario_name, scenario_config in self.scenarios.items():
            if "trigger_words" in scenario_config:
                for keyword in scenario_config["trigger_words"]:
                    if keyword in query:
                        matching_scenarios.append(scenario_name)
                        logging.debug("匹配场景: %s", scenario_name)
        
        # 检查响应模板中的例子
        for scenario_name, scenario_config in self.scenarios.items():
            if "response_templates" in scenario_config:
                for template_name, template in scenario_config["response_templates"].items():
                    if "example" in template and template["example"] in query:
                        matching_scenarios.append(scenario_name)
                        logging.debug("匹配场景: %s", scenario_name)
        
        if matching_scenarios:
            return list(set(matching_scenarios))
        else:
            logging.warning("未找到匹配的场景")
            return ["general"]

    def generate_response(self, query, context):
        """生成响应"""
        logging.info("生成响应")
        
        # 分析查询
        matching_scenarios = self.analyze_query(query)
        
        # 查找响应模板
        responses = []
        for scenario_name in matching_scenarios:
            scenario_config = self.scenarios.get(scenario_name, {})
            if "response_templates" in scenario_config:
                for template_name, template in scenario_config["response_templates"].items():
                    # 匹配响应模板的例子
                    if "example" in template and template["example"] in query:
                        responses.append(template["content"])
                    # 匹配响应模板的标题
                    elif "title" in template and template["title"] in query:
                        responses.append(template["content"])
                    # 如果没有匹配到例子或标题，返回该场景的所有响应模板
                    else:
                        responses.append(template["content"])
        
        # 通用响应
        if not responses:
            responses.append(self.get_general_response(query, context))
        
        # 合并响应
        return self.merge_responses(responses)

    def get_general_response(self, query, context):
        """通用响应"""
        return """
我是您的客户服务智能助手。我可以帮助您解决以下问题：

📚 OpenClaw 系统管理
🔧 技术问题排查
💬 多渠道沟通
📊 配置优化和故障排除
📝 内容创作与编辑
📈 科技金融热点分析
🎯 任务管理和跟踪

请告诉我您的具体问题，我会提供专业的解决方案。
""".strip()

    def merge_responses(self, responses):
        """合并多个响应"""
        if not responses:
            return self.get_general_response("", {})
        
        merged_response = []
        for response in responses:
            if response not in merged_response:
                merged_response.append(response)
        
        return "\n\n".join(merged_response)

    def run(self, query, context):
        """执行技能"""
        try:
            response = self.generate_response(query, context)
            logging.info("技能执行成功")
            return {"success": True, "response": response}
        except Exception as e:
            logging.error("技能执行失败: %s", e)
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    # 示例使用
    agent = CustomerServiceAgent()
    
    # 测试查询
    test_queries = [
        "我的OpenClaw系统无法启动，怎么办？",
        "帮我检查一下系统状态",
        "我需要写一篇公众号文章，帮我起个标题",
        "如何跟踪项目进度"
    ]
    
    for query in test_queries:
        print(f"\n=== 查询: {query} ===")
        result = agent.run(query, {})
        if result["success"]:
            print(result["response"])
        else:
            print(f"错误: {result['error']}")