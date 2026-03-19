from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.crud import question_crud, user_progress_crud
from app.models import Question
from app.schemas.question import QuestionResult


class QuizService:
    SUBJECT_SKILLS = {
        "FSA": {
            "hit": "你发动了“现金流冲击”，企业怪护甲被击穿。",
            "miss": "财报迷雾反噬，你的精神力被会计口径偷走了。",
            "mentor_win": "这波判断很稳，说明你开始真正读懂报表语言了。",
            "mentor_lose": "先别急，错在口径判断很正常，我会帮你把报表逻辑重新串起来。",
        },
        "Corporate Issuers": {
            "hit": "你打出“资本结构重组”，公司治理怪被当场压制。",
            "miss": "融资决策失误引发连锁反应，你被管理层噪音干扰了。",
            "mentor_win": "很好，你已经能把公司目标和融资工具对应起来了。",
            "mentor_lose": "这类题容易被表面选项带偏，我们回到公司目标再做判断。",
        },
        "Equity": {
            "hit": "你触发了“估值暴击”，金币掉落翻倍。",
            "miss": "估值幻象命中，你被市场噪音打断了节奏。",
            "mentor_win": "不错，估值不是背答案，是抓住定价逻辑。",
            "mentor_lose": "这题不是你不会，是定价锚点还没站稳，解析里我带你重建。",
        },
        "Fixed Income": {
            "hit": "你展开“久期护盾”，利率冲击被稳稳化解。",
            "miss": "收益率曲线反扑，你的精神力被债券波动带走了。",
            "mentor_win": "很好，固收题一旦抓住现金流和折现，节奏就稳了。",
            "mentor_lose": "先别急，固收题通常不是难，是信息太多，我们一步步拆现值。",
        },
        "Economics": {
            "hit": "你发动“宏观脉冲”，政策与汇率迷雾被瞬间拨开。",
            "miss": "宏观噪音涌来，你被通胀和周期错位打乱了判断。",
            "mentor_win": "很好，你已经能从变量关系里抓住宏观主线了。",
            "mentor_lose": "宏观题最怕硬记结论，我们先把变量之间的方向关系捋顺。",
        },
        "Alternative": {
            "hit": "你放出“另类配置切换”，冷门资产怪被精准克制。",
            "miss": "流动性陷阱触发，你在另类资产战里吃了闷亏。",
            "mentor_win": "不错，这类题关键就是认清资产特性，而不是套通用模板。",
            "mentor_lose": "另类题常见误区是把不同资产混成一类，我们把标签重新贴清楚。",
        },
        "Quant": {
            "hit": "你施放“统计演算”，公式矩阵被瞬间拆穿。",
            "miss": "公式风暴袭来，你被符号和条件一起压住了。",
            "mentor_win": "很好，量化题就是把条件翻译成公式动作，你做到了。",
            "mentor_lose": "量化题不用硬扛，我们把题干翻译成已知、未知和公式就轻松很多。",
        },
        "Ethics": {
            "hit": "你开启了“合规结界”，陷阱题被当场净化。",
            "miss": "道德陷阱触发，审判庭扣除了你的精神力。",
            "mentor_win": "你守住了底线题，考试里这类分数非常关键。",
            "mentor_lose": "伦理题最怕想太多，我们回到标准框架，一步一步排。",
        },
        "Derivatives": {
            "hit": "你甩出“Delta 斩击”，高波动目标当场失衡。",
            "miss": "高杠杆震荡袭来，你的精神力被瞬间收割。",
            "mentor_win": "很好，复杂结构也能拆成基础风险因子来理解。",
            "mentor_lose": "衍生品先别硬扛，先把 payoff 和方向感分开看就容易多了。",
        },
        "Portfolio": {
            "hit": "你下达“资产配置指令”，整支组合火力被同步放大。",
            "miss": "风险预算失衡，整支组合被回撤怪反推了一步。",
            "mentor_win": "很好，组合题的关键就是在风险和目标之间找到平衡。",
            "mentor_lose": "这类题别急着选，先看目标、约束和风险，再排干扰项。",
        },
    }

    def get_next_question(
        self,
        db: Session,
        *,
        user_id: str,
        subject: str | None = None,
        difficulty: str | None = None,
    ) -> Question:
        adjusted_difficulty = difficulty
        if subject and not difficulty:
            recent_attempts = user_progress_crud.get_recent_subject_attempts(
                db,
                user_id=user_id,
                subject=subject,
                limit=3,
            )
            if len(recent_attempts) >= 2 and all(
                attempt.is_correct is False for attempt in recent_attempts[:2]
            ):
                adjusted_difficulty = "Easy"

        question = question_crud.get_next_unfinished(
            db,
            user_id=user_id,
            subject=subject,
            difficulty=adjusted_difficulty,
        )
        if not question and adjusted_difficulty and adjusted_difficulty != difficulty:
            question = question_crud.get_next_unfinished(
                db,
                user_id=user_id,
                subject=subject,
                difficulty=difficulty,
            )
        if not question:
            raise HTTPException(status_code=404, detail="No unfinished question found.")
        return question

    def submit_answer(
        self,
        db: Session,
        *,
        question_id: int,
        user_id: str,
        user_answer: str,
    ) -> QuestionResult:
        question = question_crud.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found.")

        normalized_answer = user_answer.strip().upper()
        is_correct = normalized_answer == question.answer.upper()

        user_progress_crud.create(
            db,
            user_id=user_id,
            question_id=question_id,
            user_answer=normalized_answer,
            is_correct=is_correct,
        )

        xp_gained = 25 if is_correct else 8
        gold_gained = 18 if is_correct else 4
        hp_change = 0 if is_correct else -20
        battle_event = self._battle_event(question.subject, is_correct)
        mentor_message = self._mentor_message(question.subject, is_correct)

        return QuestionResult(
            question_id=question.id,
            user_answer=normalized_answer,
            correct_answer=question.answer,
            is_correct=is_correct,
            explanation_hint="Call /api/v1/ai/explain for a deeper walkthrough.",
            xp_gained=xp_gained,
            gold_gained=gold_gained,
            hp_change=hp_change,
            battle_event=battle_event,
            mentor_message=mentor_message,
        )

    def _battle_event(self, subject: str, is_correct: bool) -> str:
        config = self.SUBJECT_SKILLS.get(subject, {})
        return config.get("hit" if is_correct else "miss", "你打出了有效连击。" if is_correct else "你受到了概念怪的反击。")

    def _mentor_message(self, subject: str, is_correct: bool) -> str:
        config = self.SUBJECT_SKILLS.get(subject, {})
        return config.get(
            "mentor_win" if is_correct else "mentor_lose",
            "节奏很好，继续推进下一层。" if is_correct else "别被一次失误打乱，我们把这道题拆开再吃透。",
        )


quiz_service = QuizService()
