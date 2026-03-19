from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.models import Question, UserProfile, UserProgress
from app.schemas.game import GameDashboardResponse, PlayerProfile, SubjectStatus

SUBJECT_CONFIG = [
    {
        "key": "FSA",
        "name": "财报炼金室",
        "stat_name": "财务分析力",
        "description": "针对企业怪造成额外穿透伤害，擅长拆解三大报表。",
    },
    {
        "key": "Corporate Issuers",
        "name": "公司战略舱",
        "stat_name": "公司发行感知",
        "description": "强化资本结构与治理判断，擅长拆公司决策与融资动作。",
    },
    {
        "key": "Equity",
        "name": "估值交易厅",
        "stat_name": "估值直觉",
        "description": "提升暴击金币概率，适合做估值与行业判断。",
    },
    {
        "key": "Fixed Income",
        "name": "固收防线",
        "stat_name": "久期护盾",
        "description": "稳住利率冲击与债券定价，适合打持久型副本。",
    },
    {
        "key": "Economics",
        "name": "宏观观测站",
        "stat_name": "宏观研判力",
        "description": "提前感知通胀、汇率与政策变化，擅长看大势。",
    },
    {
        "key": "Alternative",
        "name": "另类资产库",
        "stat_name": "另类配置感",
        "description": "理解私募、不动产和大宗商品，在偏门战里更灵活。",
    },
    {
        "key": "Quant",
        "name": "量化演算室",
        "stat_name": "量化推演力",
        "description": "提升公式拆解与概率命中率，适合吃透计算型关卡。",
    },
    {
        "key": "Ethics",
        "name": "伦理审判庭",
        "stat_name": "伦理抗性",
        "description": "降低陷阱题伤害，稳定通过道德与合规考验。",
    },
    {
        "key": "Derivatives",
        "name": "衍生品实验场",
        "stat_name": "衍生品操控力",
        "description": "驾驭高风险高收益关卡，理解期权与远期结构。",
    },
    {
        "key": "Portfolio",
        "name": "组合指挥部",
        "stat_name": "配置统筹力",
        "description": "统领风险收益配置，让全局战斗节奏更平稳。",
    },
]

RANK_TIERS = [
    (1, "投行实习生"),
    (3, "研究员"),
    (5, "基金经理"),
    (7, "魔海基金经理"),
]


class GameService:
    def get_dashboard(self, db: Session, *, user_id: str) -> GameDashboardResponse:
        user_profile = (
            db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        )
        progress_rows = (
            db.query(UserProgress, Question.subject)
            .join(Question, Question.id == UserProgress.question_id)
            .filter(UserProgress.user_id == user_id)
            .all()
        )

        total_answered = len(progress_rows)
        total_correct = sum(1 for progress, _ in progress_rows if progress.is_correct)
        xp = total_correct * 25 + (total_answered - total_correct) * 8
        gold = total_correct * 18 + total_answered * 3
        level = 1 + xp // 60
        accuracy = round((total_correct / total_answered) * 100, 1) if total_answered else 0.0

        profile = PlayerProfile(
            user_id=user_id,
            display_name=user_profile.display_name if user_profile else user_id,
            level=level,
            title=self._title_for_level(level),
            xp=xp,
            gold=gold,
            total_answered=total_answered,
            total_correct=total_correct,
            accuracy=accuracy,
        )

        subject_rows = (
            db.query(
                Question.subject,
                func.count(UserProgress.id),
                func.sum(case((UserProgress.is_correct.is_(True), 1), else_=0)),
            )
            .join(Question, Question.id == UserProgress.question_id)
            .filter(UserProgress.user_id == user_id)
            .group_by(Question.subject)
            .all()
        )
        subject_map = {
            subject: {
                "answered": answered or 0,
                "correct": correct or 0,
            }
            for subject, answered, correct in subject_rows
        }
        total_question_rows = (
            db.query(Question.subject, func.count(Question.id))
            .group_by(Question.subject)
            .all()
        )
        total_question_map = {
            subject: total or 0
            for subject, total in total_question_rows
        }

        recommended_subject = self._recommended_subject(subject_map)
        subjects = []
        for config in SUBJECT_CONFIG:
            stats = subject_map.get(config["key"], {"answered": 0, "correct": 0})
            answered = stats["answered"]
            correct = stats["correct"]
            subject_accuracy = round((correct / answered) * 100, 1) if answered else 0.0
            subjects.append(
                SubjectStatus(
                    key=config["key"],
                    name=config["name"],
                    stat_name=config["stat_name"],
                    description=config["description"],
                    total_questions=total_question_map.get(config["key"], 0),
                    answered=answered,
                    correct=correct,
                    accuracy=subject_accuracy,
                    recommended=config["key"] == recommended_subject,
                )
            )

        return GameDashboardResponse(
            profile=profile,
            subjects=subjects,
            current_arc="办公室备战 -> 投行副本答题 -> 战斗结算 -> AI 导师复盘",
        )

    def _recommended_subject(self, subject_map: dict[str, dict[str, int]]) -> str:
        for config in SUBJECT_CONFIG:
            subject_key = config["key"]
            if subject_map.get(subject_key, {}).get("answered", 0) == 0:
                return subject_key
        weakest_subject = min(
            SUBJECT_CONFIG,
            key=lambda item: (
                (
                    subject_map.get(item["key"], {}).get("correct", 0)
                    / subject_map.get(item["key"], {}).get("answered", 1)
                ),
                subject_map.get(item["key"], {}).get("answered", 0),
            ),
        )
        return weakest_subject["key"]

    def _title_for_level(self, level: int) -> str:
        title = RANK_TIERS[0][1]
        for min_level, candidate in RANK_TIERS:
            if level >= min_level:
                title = candidate
        return title


game_service = GameService()
