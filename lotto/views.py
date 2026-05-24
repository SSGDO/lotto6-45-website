from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

import random
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import LottoGame, LottoRound, LottoTicket

# 관리자 확인 함수
def is_admin(user):
    return user.is_staff


# 회원가입
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)    # 가입 후 자동 로그인
            return redirect('lotto:index')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


# -- 로그인 사용자 기능
def index(request):
    return render(request, 'lotto/index.html')

@login_required
def purchase(request):
    rounds = LottoRound.objects.filter(is_drawn=False).order_by('-round_number')
    
    if request.method == 'POST':
        round_id = request.POST.get('round_id')
        round = LottoRound.objects.get(id=round_id)
        ticket = LottoTicket.objects.create(user=request.user, round=round)
        
        game_count = int(request.POST.get('game_count', 1))
        for i in range(1, game_count + 1):
            is_auto = request.POST.get(f'is_auto_{i}') == 'true'
            if is_auto:
                nums = random.sample(range(1, 46), 6)
                nums.sort()
            else:
                nums = [
                    int(request.POST.get(f'num1_{i}')),
                    int(request.POST.get(f'num2_{i}')),
                    int(request.POST.get(f'num3_{i}')),
                    int(request.POST.get(f'num4_{i}')),
                    int(request.POST.get(f'num5_{i}')),
                    int(request.POST.get(f'num6_{i}')),
                ]
            LottoGame.objects.create(
                ticket=ticket,
                num1=nums[0], num2=nums[1], num3=nums[2],
                num4=nums[3], num5=nums[4], num6=nums[5],
                is_auto=is_auto
            )
        return redirect('lotto:my_tickets')

    return render(request, 'lotto/purchase.html', {'rounds': rounds})

@login_required
def my_tickets(request):
    tickets = LottoTicket.objects.filter(
        user=request.user
    ).select_related('round').order_by('-purchased_at')

    return render(request, 'lotto/my_tickets.html', {'tickets': tickets})

@login_required
def check_winning(request):
    games = LottoGame.objects.filter(
        ticket__user=request.user,
        ticket__round__is_drawn=True,
        rank__gt=0
    ).select_related('ticket__round').order_by('-ticket__purchased_at')

    total_prize = sum(game.prize for game in games)

    return render(request, 'lotto/check_winning.html', {
        'games': games,
        'total_prize': total_prize,
    })


# -- 관리자 기능
@login_required
@user_passes_test(is_admin)
def admin_panel(request):
    total_rounds = LottoRound.objects.count()
    total_tickets = LottoTicket.objects.count()
    total_games = LottoGame.objects.count()
    recent_round = LottoRound.objects.order_by('-round_number').first()

    return render(request, 'lotto/admin_panel.html', {
        'total_rounds': total_rounds,
        'total_tickets': total_tickets,
        'total_games': total_games,
        'recent_round': recent_round,
    })

@login_required
@user_passes_test(is_admin)
def admin_sales(request):
    rounds = LottoRound.objects.all().order_by('-round_number')
    selected_round = request.GET.get('round')
    
    if selected_round:
        tickets = LottoTicket.objects.filter(
            round__round_number=selected_round
        ).select_related('user', 'round')
    else:
        tickets = LottoTicket.objects.all().select_related('user', 'round')
    
    return render(request, 'lotto/admin_sales.html', {
        'tickets': tickets,
        'rounds': rounds,
        'selected_round': selected_round,
    })

@login_required
@user_passes_test(is_admin)
def admin_draw(request):
    if request.method == 'POST':
        round_number = request.POST.get('round_number')
        draw_date = request.POST.get('draw_date')
        LottoRound.objects.create(
            round_number=round_number,
            draw_date=draw_date
        )
        return redirect('lotto:admin_draw')
    
    rounds = LottoRound.objects.all().order_by('-round_number')
    return render(request, 'lotto/admin_draw.html', {'rounds': rounds})

@login_required
@user_passes_test(is_admin)
def do_draw(request, round_id):
    if request.method == 'POST':
        round = LottoRound.objects.get(id=round_id)
        
        if round.is_drawn:
            return redirect('lotto:admin_draw')
        
        # 당첨번호 7개 추첨 (6개 + 보너스 1개)
        numbers = random.sample(range(1, 46), 7)
        round.win_num1 = numbers[0]
        round.win_num2 = numbers[1]
        round.win_num3 = numbers[2]
        round.win_num4 = numbers[3]
        round.win_num5 = numbers[4]
        round.win_num6 = numbers[5]
        round.bonus_num = numbers[6]
        round.is_drawn = True
        round.save()

        # 해당 회차 전체 게임 당첨 등수 계산
        winning_nums = set(numbers[:6])
        bonus = numbers[6]
        
        games = LottoGame.objects.filter(ticket__round=round)
        for game in games:
            my_nums = {game.num1, game.num2, game.num3,
                      game.num4, game.num5, game.num6}
            match = len(winning_nums & my_nums)
            bonus_match = bonus in my_nums

            if match == 6:
                game.rank = 1
                game.prize = 2000000000
            elif match == 5 and bonus_match:
                game.rank = 2
                game.prize = 50000000
            elif match == 5:
                game.rank = 3
                game.prize = 1500000
            elif match == 4:
                game.rank = 4
                game.prize = 50000
            elif match == 3:
                game.rank = 5
                game.prize = 5000
            else:
                game.rank = 0
                game.prize = 0
            game.save()

        return redirect('lotto:admin_draw')

@login_required
@user_passes_test(is_admin)
def admin_winners(request):
    rounds = LottoRound.objects.filter(is_drawn=True).order_by('-round_number')
    selected_round = request.GET.get('round')
    selected_rank = request.GET.get('rank')

    games = LottoGame.objects.filter(rank__gt=0).select_related(
        'ticket__user', 'ticket__round'
    )

    if selected_round:
        games = games.filter(ticket__round__round_number=selected_round)
    if selected_rank:
        games = games.filter(rank=selected_rank)

    return render(request, 'lotto/admin_winners.html', {
        'games': games,
        'rounds': rounds,
        'selected_round': selected_round,
        'selected_rank': selected_rank,
    })