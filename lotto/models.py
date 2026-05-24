from django.db import models
from django.conf import settings

class LottoRound(models.Model):
    round_number = models.IntegerField(default=0, unique=True)  # 회차 번호. Primary Key(중복 불가)
    draw_date = models.DateField("draw date")   # 추첨일
    win_num1 = models.PositiveSmallIntegerField(default=0)  # 당첨번호 6개
    win_num2 = models.PositiveSmallIntegerField(default=0)
    win_num3 = models.PositiveSmallIntegerField(default=0)
    win_num4 = models.PositiveSmallIntegerField(default=0)
    win_num5 = models.PositiveSmallIntegerField(default=0)
    win_num6 = models.PositiveSmallIntegerField(default=0)
    bonus_num = models.PositiveSmallIntegerField(default=0) # 보너스 번호
    is_drawn = models.BooleanField(default=False)   # 추첨 완료 여부

class LottoTicket(models.Model):
    user = models.ForeignKey(   # settings.AUTH_USER_MODEL 외래 키
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    round = models.ForeignKey(  # LottoRound 외래 키
        LottoRound,
        on_delete=models.CASCADE
    )
    purchased_at = models.DateTimeField(auto_now_add=True)

class LottoGame(models.Model):
    ticket = models.ForeignKey( # LottoTicket 외래 키
        LottoTicket,
        on_delete=models.CASCADE
    )
    num1 = models.PositiveSmallIntegerField(default=0)  # 번호 6개
    num2 = models.PositiveSmallIntegerField(default=0)
    num3 = models.PositiveSmallIntegerField(default=0)
    num4 = models.PositiveSmallIntegerField(default=0)
    num5 = models.PositiveSmallIntegerField(default=0)
    num6 = models.PositiveSmallIntegerField(default=0)
    is_auto = models.BooleanField() # 자동/수동 구분
    rank = models.PositiveSmallIntegerField(null=True, blank=True)  # 당첨 등수
    prize = models.PositiveIntegerField(null=True, blank=True)  # 당첨 금액

