from dataclasses import dataclass

import httpx


def build_script_prompt(user_prompt: str) -> str:
    return (
        "Create a Python Netmiko automation script for Cisco IOS/IOS-XE switches.\n"
        "The script must define exactly this entrypoint:\n"
        "def run(connection, device, variables, logger):\n"
        "Use the provided Netmiko connection object; do not create a new SSH connection.\n"
        "Log useful progress with logger.info().\n"
        f"User request: {user_prompt}\n"
    )


@dataclass(frozen=True)
class AiProvider:
    name: str
    api_key: str
    base_url: str
    model: str

    async def generate_script(self, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": build_script_prompt(prompt)}],
                    "temperature": 0.2,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]


def select_provider(name: str, api_key: str) -> AiProvider:
    if name == "openai":
        return AiProvider(name="openai", api_key=api_key, base_url="https://api.openai.com/v1", model="gpt-4.1-mini")
    if name == "deepseek":
        return AiProvider(name="deepseek", api_key=api_key, base_url="https://api.deepseek.com", model="deepseek-chat")
    raise ValueError(f"Unsupported AI provider: {name}")
