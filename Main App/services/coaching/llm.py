import os
from groq import NotFoundError
from services.config.workout_config import PROMPT

DEFAULT_MODELS = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]


class LLMCoach:
    def __init__(self, groq_client, model=None):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT
        env_model = (os.environ.get("GROQ_MODEL") or "").strip()
        self.models = []
        for candidate in (model, env_model, *DEFAULT_MODELS):
            if candidate and candidate not in self.models:
                self.models.append(candidate)
        self.active_model = self.models[0]

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt}
        ]

        candidates = [self.active_model] + [m for m in self.models if m != self.active_model]
        last_error = None

        for model_name in candidates:
            try:
                kwargs = {
                    "model": model_name,
                    "messages": messages,
                    "temperature": 0.4,
                    "max_completion_tokens": 256,
                }
                if "gpt-oss" in model_name:
                    kwargs["reasoning_effort"] = "low"

                response = self.client.chat.completions.create(**kwargs)
                text = (response.choices[0].message.content or "").strip()
                if text:
                    self.active_model = model_name
                    self.history.append({"role": "assistant", "content": text})
                    return text
            except NotFoundError as exc:
                last_error = exc
                continue

        if last_error is not None:
            raise last_error
        return ""
    