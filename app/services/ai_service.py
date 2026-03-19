import json
from pathlib import Path
import re

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud import question_crud


class AIService:
    def __init__(self) -> None:
        self._client = None
        self._solution_cache = None

    def build_explanation(
        self,
        db: Session,
        *,
        question_id: int,
        user_answer: str,
        context: str | None = None,
    ) -> dict:
        question = question_crud.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found.")

        solution_preview = self._get_solution_preview(
            subject=question.subject,
            content=question.content,
        )

        if settings.default_ai_provider == "openai":
            explanation = self._build_openai_explanation(
                question=question,
                user_answer=user_answer,
                context=context,
                solution_preview=solution_preview,
            )
        else:
            explanation = self._build_mock_explanation(
                question=question,
                user_answer=user_answer,
                context=context,
                solution_preview=solution_preview,
            )

        return {
            "question_id": question.id,
            "subject": question.subject,
            "question_content": question.content,
            "user_answer": user_answer.strip().upper(),
            "correct_answer": question.answer.upper(),
            "options": question.options,
            "explanation": explanation,
        }

    def translate_question(
        self,
        db: Session,
        *,
        question_id: int,
        target_language: str = "zh-CN",
    ) -> dict:
        question = question_crud.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found.")

        normalized_language = target_language.strip() or "zh-CN"
        if settings.default_ai_provider == "openai":
            translated_content, translated_options = self._translate_question_with_openai(
                question=question,
                target_language=normalized_language,
            )
        else:
            translated_content, translated_options = self._translate_question_with_mock(question)

        return {
            "question_id": question.id,
            "subject": question.subject,
            "target_language": normalized_language,
            "translated_content": translated_content,
            "translated_options": translated_options,
        }

    def _get_solution_preview(self, *, subject: str, content: str) -> str | None:
        if self._solution_cache is None:
            bank_path = Path("docs/parsed/cfa_question_bank.json")
            solution_cache = {}
            if bank_path.exists():
                try:
                    records = json.loads(bank_path.read_text(encoding="utf-8"))
                    solution_cache = {
                        (item.get("subject"), item.get("content")): item.get("solution_preview", "")
                        for item in records
                    }
                except Exception:
                    solution_cache = {}
            self._solution_cache = solution_cache

        preview = self._solution_cache.get((subject, content), "")
        return preview.strip() or None

    def _translate_question_with_openai(self, *, question, target_language: str) -> tuple[str, dict[str, str]]:
        client = self._get_client()
        prompt = self._build_translation_prompt(
            question=question,
            target_language=target_language,
        )

        try:
            response = client.responses.create(
                model=settings.openai_model,
                store=False,
                reasoning={"effort": "low"},
                instructions=(
                    "You are a precise financial translator. "
                    "Translate CFA Level 1 questions into natural Simplified Chinese. "
                    "Keep finance terminology accurate and preserve answer labels."
                ),
                input=prompt,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"OpenAI request failed: {exc}",
            ) from exc

        text = getattr(response, "output_text", "").strip()
        if not text:
            raise HTTPException(
                status_code=502,
                detail="OpenAI returned an empty translation.",
            )

        normalized_text = text.strip()
        if normalized_text.startswith("```"):
            normalized_text = normalized_text.strip("`")
            normalized_text = normalized_text.replace("json\n", "", 1).strip()

        try:
            payload = json.loads(normalized_text)
        except json.JSONDecodeError as exc:
            raise HTTPException(
                status_code=502,
                detail="OpenAI returned invalid translation JSON.",
            ) from exc

        translated_content = str(payload.get("translated_content", "")).strip()
        translated_options_raw = payload.get("translated_options", {})
        translated_options = {
            str(label): str(content).strip()
            for label, content in translated_options_raw.items()
        }

        if not translated_content or set(translated_options.keys()) != set(question.options.keys()):
            raise HTTPException(
                status_code=502,
                detail="OpenAI returned incomplete translated question data.",
            )

        return translated_content, translated_options

    def _translate_question_with_mock(self, question) -> tuple[str, dict[str, str]]:
        translated_content = f"[中文翻译需配置 OpenAI] {question.content}"
        translated_options = {
            label: f"[待翻译] {content}"
            for label, content in question.options.items()
        }
        return translated_content, translated_options

    def _build_openai_explanation(
        self,
        *,
        question,
        user_answer: str,
        context: str | None,
        solution_preview: str | None,
    ) -> str:
        client = self._get_client()
        prompt = self._build_user_prompt(
            question=question,
            user_answer=user_answer,
            context=context,
            solution_preview=solution_preview,
        )

        try:
            response = client.responses.create(
                model=settings.openai_model,
                store=False,
                reasoning={"effort": settings.openai_reasoning_effort},
                instructions=(
                    "You are a CFA Level 1 tutor for Chinese learners. "
                    "Rewrite the reasoning so it is easy to understand but still exam-focused. "
                    "Always reply in concise Markdown Chinese. "
                    "Do not use LaTeX, tables, or placeholders. "
                    "Prefer specific reasoning tied to the stem and options over generic teaching."
                ),
                input=prompt,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"OpenAI request failed: {exc}",
            ) from exc

        explanation = getattr(response, "output_text", "").strip()
        if not explanation:
            raise HTTPException(
                status_code=502,
                detail="OpenAI returned an empty explanation.",
            )

        return explanation

    def _build_mock_explanation(
        self,
        *,
        question,
        user_answer: str,
        context: str | None,
        solution_preview: str | None,
    ) -> str:
        concept_name = question.concept.name if question.concept else "General CFA concept"
        chosen_answer = user_answer.strip().upper()
        preview_sentence = self._clean_solution_preview(solution_preview)
        wrong_option_lines = []
        for label, option_text in question.options.items():
            if label == question.answer:
                continue
            reason = "这个选项没有满足题干里的关键条件。"
            if label == chosen_answer:
                reason = "这就是最容易误选的干扰项，看起来接近，但和题干要求并不完全一致。"
            wrong_option_lines.append(f"- {label}: {option_text}\n  {reason}")
        return f"""# AI Genius Explain

## 这题核心考什么
这题考的是 {concept_name}。先抓题干真正比较的对象，再看哪个选项和题干条件完全一致。

## 为什么选 {question.answer}
正确答案是 {question.answer}，因为它最直接满足题干条件。{preview_sentence or f"从选项内容看，{question.answer} 比其他项更贴近题干考点。"}
你如果选了 {chosen_answer}，常见误区通常是把表面关键词当成结论，没有继续核对题干条件。

## 其他选项为什么不对
{chr(10).join(wrong_option_lines)}

## 一句话记忆
做这类题时，先看题干在问什么，再逐个排除不完全符合条件的选项。
"""

    def _build_user_prompt(
        self,
        *,
        question,
        user_answer: str,
        context: str | None,
        solution_preview: str | None,
    ) -> str:
        concept_name = question.concept.name if question.concept else "General CFA concept"
        context_block = context.strip() if context else "无额外上下文。"
        solution_block = solution_preview or "无可用的原始解析摘要。"
        option_lines = "\n".join(
            f"- {label}: {content}" for label, content in question.options.items()
        )

        return f"""
你是一个 CFA Level 1 专家。用户在一道关于 {question.subject} 的题目中需要帮助。

题目知识点: {concept_name}
题目难度: {question.difficulty}
题干:
{question.content}

选项:
{option_lines}

用户答案: {user_answer.upper()}
正确答案: {question.answer}
补充上下文: {context_block}
题库原始解析摘要: {solution_block}

请严格按下面格式输出 Markdown，标题必须与下面完全一致：
## 这题核心考什么
用 1 到 2 句话点出题目真正考的判断点。

## 为什么选 {question.answer}
用 2 到 3 句话解释为什么正确答案对。如果用户答错，顺手点出他最可能错在哪里。

## 其他选项为什么不对
把错误选项逐条解释清楚。每个错误选项写 1 句，尽量直接对照题干。

## 一句话记忆
最后给 1 句面向考试记忆的总结。

额外要求：
1. 默认用简体中文回答，专业术语可保留英文。
2. 要短，但不能空泛，优先使用题干、选项和原始解析摘要里的具体理由。
3. 不要输出公式、表格、代码块、占位符或泛泛鸡汤。
4. 其他选项为什么不对这一节，只解释错误选项，不要重复解释正确选项。
""".strip()

    def _build_translation_prompt(self, *, question, target_language: str) -> str:
        return json.dumps(
            {
                "task": "translate_cfa_question",
                "target_language": target_language,
                "subject": question.subject,
                "question_content": question.content,
                "options": question.options,
                "requirements": [
                    "Translate into natural Simplified Chinese suitable for CFA candidates in China.",
                    "Keep option labels exactly as A/B/C.",
                    "Do not explain or add commentary.",
                    "Return strict JSON only.",
                    "Preserve technical finance meaning.",
                ],
                "output_schema": {
                    "translated_content": "string",
                    "translated_options": {
                        "A": "string",
                        "B": "string",
                        "C": "string",
                    },
                },
            },
            ensure_ascii=False,
        )

    def _get_client(self):
        if self._client is not None:
            return self._client

        if not settings.openai_api_key:
            raise HTTPException(
                status_code=500,
                detail="OPENAI_API_KEY is not configured. Set it or switch AI_PROVIDER=mock.",
            )

        try:
            from openai import OpenAI
        except ModuleNotFoundError as exc:
            raise HTTPException(
                status_code=500,
                detail="OpenAI SDK is not installed. Run `pip install -r requirements.txt`.",
            ) from exc

        client_kwargs = {"api_key": settings.openai_api_key}
        if settings.openai_base_url:
            client_kwargs["base_url"] = settings.openai_base_url

        self._client = OpenAI(**client_kwargs)
        return self._client

    def _clean_solution_preview(self, solution_preview: str | None) -> str:
        if not solution_preview:
            return ""
        cleaned = " ".join(solution_preview.split())
        cleaned = re.sub(r"Solution\s*-\d+-\s*", "", cleaned)
        cleaned = cleaned.replace("A. Correct because", "正确答案的关键理由是")
        cleaned = cleaned.replace("B. Correct because", "正确答案的关键理由是")
        cleaned = cleaned.replace("C. Correct because", "正确答案的关键理由是")
        if " B. Incorrect" in cleaned:
            cleaned = cleaned.split(" B. Incorrect", 1)[0]
        if " C. Incorrect" in cleaned:
            cleaned = cleaned.split(" C. Incorrect", 1)[0]
        return cleaned.strip().rstrip(".")


ai_service = AIService()
