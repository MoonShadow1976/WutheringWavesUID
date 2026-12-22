from pydantic import BaseModel, Field


class EnemyDetailData(BaseModel):
    enemy_resistance: int = Field(default=10)  # 怪物抗性
    enemy_level: int = Field(default=90)  # 怪物等级
    enemy_defense_level: int = Field(default=1)  # 怪物防御级别 常态1，提升2
