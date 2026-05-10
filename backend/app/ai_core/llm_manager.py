import os
from typing import Any
from langchain_openai import ChatOpenAI
from zhipuai import ZhipuAI
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration


class ChatZhipuAI(BaseChatModel):
    client: Any = None
    model: str = "glm-4"

    def __init__(self, api_key: str, model: str = "glm-4", **kwargs):
        kwargs.pop('api_key', None)
        super().__init__(**kwargs)
        self.client = ZhipuAI(api_key=api_key)
        self.model = model

    @property
    def _llm_type(self) -> str:
        return "zhipuai"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list = None,
        run_manager: object = None,
        **kwargs: Any,
    ) -> ChatResult:
        zhipu_messages = []
        for msg in messages:
            if isinstance(msg, SystemMessage):
                zhipu_messages.append({"role": "system", "content": msg.content})
            elif isinstance(msg, HumanMessage):
                zhipu_messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                zhipu_messages.append({"role": "assistant", "content": msg.content})

        if not zhipu_messages:
            zhipu_messages = [{"role": "user", "content": "你好"}]

        try:
            if 'api_key' in kwargs:
                kwargs.pop('api_key')

            response = self.client.chat.completions.create(
                model=self.model,
                messages=zhipu_messages,
                **kwargs
            )

            text = response.choices[0].message.content

            generation = ChatGeneration(
                message=AIMessage(content=text),
                text=text
            )

            return ChatResult(generations=[generation])
        except Exception as e:
            raise RuntimeError(f"调用智谱AI API失败: {str(e)}")


class ChatDeepSeek(BaseChatModel):
    import requests

    client: Any = None
    model: str = "deepseek-chat"
    api_key: str = None
    base_url: str = "https://api.deepseek.com/v1"

    def __init__(self, api_key: str, model: str = "deepseek-chat", **kwargs):
        kwargs.pop('api_key', None)
        super().__init__(**kwargs)
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.deepseek.com/v1"

    @property
    def _llm_type(self) -> str:
        return "deepseek"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list = None,
        run_manager: object = None,
        **kwargs: Any,
    ) -> ChatResult:
        deepseek_messages = []
        for msg in messages:
            if isinstance(msg, SystemMessage):
                deepseek_messages.append({"role": "system", "content": msg.content})
            elif isinstance(msg, HumanMessage):
                deepseek_messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                deepseek_messages.append({"role": "assistant", "content": msg.content})

        if not deepseek_messages:
            deepseek_messages = [{"role": "user", "content": "你好"}]

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "messages": deepseek_messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 1024)
            }

            response = self.requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise RuntimeError(f"DeepSeek API错误: {response.text}")

            response_data = response.json()
            text = response_data["choices"][0]["message"]["content"]

            generation = ChatGeneration(
                message=AIMessage(content=text),
                text=text
            )

            return ChatResult(generations=[generation])
        except Exception as e:
            raise RuntimeError(f"调用DeepSeek API失败: {str(e)}")


class ContextAwareLocalModel(BaseChatModel):
    @property
    def _llm_type(self) -> str:
        return "local"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list = None,
        run_manager: object = None,
        **kwargs: Any,
    ) -> ChatResult:
        combined_text = ""
        for msg in messages:
            combined_text += msg.content + "\n"

        context = ""
        question = ""

        if "上下文:" in combined_text and "问题:" in combined_text:
            context_start = combined_text.find("上下文:") + len("上下文:")
            question_start = combined_text.find("问题:")
            context = combined_text[context_start:question_start].strip()
            question = combined_text[question_start + len("问题:"):].strip()

            if "请提供准确、简洁且有帮助的回答。" in question:
                question = question.replace("请提供准确、简洁且有帮助的回答。", "").strip()

        if context and question:
            relevant_lines = [line.strip() for line in context.splitlines() if line.strip()]
            if relevant_lines:
                combined_info = "\n".join(relevant_lines)
                answer = f"根据知识库内容，关于「{question}」的回答如下：\n\n{combined_info}\n\n以上是基于知识库的详细回答。"
            else:
                answer = f"根据提供的上下文，我无法找到关于「{question}」的具体信息。"
        else:
            answer = f"您好！我是AI知识库助手。{combined_text[:100]}"

        generation = ChatGeneration(
            message=AIMessage(content=answer),
            text=answer
        )
        return ChatResult(generations=[generation])


class LLMManager:

    def __init__(self):
        self.models = {
            'openai': self._create_openai_model,
            'zhipuai': self._create_zhipuai_model,
            'deepseek': self._create_deepseek_model
        }

    def get_model(self, model_type='openai', **kwargs):
        if model_type in self.models:
            return self.models[model_type](**kwargs)
        else:
            raise ValueError(f"不支持的模型类型: {model_type}")

    def _create_openai_model(self, **kwargs):
        return ContextAwareLocalModel()

    def _create_zhipuai_model(self, **kwargs):
        api_key = kwargs.get('api_key') or os.getenv('ZHIPUAI_API_KEY')
        model_name = kwargs.get('model_name', 'glm-4')

        if api_key is None:
            raise ValueError("智谱AI API密钥未设置")

        return ChatZhipuAI(
            model=model_name,
            api_key=api_key
        )

    def _create_deepseek_model(self, **kwargs):
        api_key = kwargs.get('api_key') or os.getenv('DEEPSEEK_API_KEY')
        model_name = kwargs.get('model_name', 'deepseek-chat')

        if api_key is None:
            raise ValueError("DeepSeek API密钥未设置")

        return ChatDeepSeek(
            api_key=api_key,
            model=model_name
        )

    def chat(self, messages: list, model_type: str = 'openai', **kwargs) -> str:
        api_key = kwargs.pop('api_key', None)

        try:
            if not isinstance(messages, list) or len(messages) == 0:
                return "抱歉，我无法理解您的问题。请提供更明确的问题。"

            model = self.get_model(model_type, api_key=api_key)
            if not model:
                raise ValueError(f"Model {model_type} is not available")

            langchain_messages = []
            for msg in messages:
                if msg['role'] == 'system':
                    langchain_messages.append(SystemMessage(content=msg['content']))
                elif msg['role'] == 'user':
                    langchain_messages.append(HumanMessage(content=msg['content']))
                elif msg['role'] == 'assistant':
                    langchain_messages.append(AIMessage(content=msg['content']))

            response = model.invoke(langchain_messages, **kwargs)

            return response.content
        except Exception as e:
            print(f"Error in chat method: {str(e)}")
            return "抱歉，生成回答时发生错误。请稍后重试。"

    def stream_chat(self, messages: list, model_type: str = 'openai', **kwargs):
        api_key = kwargs.pop('api_key', None)

        model = self.get_model(model_type, api_key=api_key)
        if not model:
            raise ValueError(f"Model {model_type} is not available")

        langchain_messages = []
        for msg in messages:
            if msg['role'] == 'system':
                langchain_messages.append(SystemMessage(content=msg['content']))
            elif msg['role'] == 'user':
                langchain_messages.append(HumanMessage(content=msg['content']))
            elif msg['role'] == 'assistant':
                langchain_messages.append(AIMessage(content=msg['content']))

        response = model.invoke(langchain_messages, **kwargs)
        yield response.content
