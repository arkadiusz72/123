import time
import random
from IPython.display import display, HTML
import ipywidgets as widgets

# Dynamiczny kod gry oparty o interfejs HTML/Canvas i JavaScript dla płynnej rozgrywki w Colab
game_html = """
<div style="text-align: center; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; padding: 20px; border-radius: 15px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); max-width: 500px; margin: auto; color: #fff;">
    <h2 style="margin-top: 0; color: #f59e0b; text-shadow: 0 0 10px rgba(245,158,11,0.5);">🌟 ŁAPACZ GWIAZD 🌟</h2>
    <p style="font-size: 14px; color: #94a3b8; margin-bottom: 15px;">Steruj koszykiem za pomocą strzałek na klawiaturze (A / D lub Lewo / Prawo) lub przycisków pod ekranem. Łap żółte gwiazdy i unikaj czerwonych bomb!</p>
    
    <div style="display: flex; justify-content: space-around; font-size: 18px; font-weight: bold; margin-bottom: 10px;">
        <span style="color: #10b981;">Punkty: <span id="score-val">0</span></span>
        <span style="color: #ef4444;">Życia: <span id="lives-val">3</span></span>
    </div>

    <canvas id="gameCanvas" width="400" height="400" style="background: radial-gradient(circle, #1e293b 0%, #0f172a 100%); border: 3px solid #334155; border-radius: 8px;"></canvas>
    
    <div style="margin-top: 15px;">
        <button id="btn-left" style="background: #3b82f6; border: none; color: white; padding: 12px 24px; font-size: 18px; font-weight: bold; border-radius: 8px; margin: 5px; cursor: pointer; transition: 0.2s;">◀ LEWO</button>
        <button id="btn-restart" style="background: #10b981; border: none; color: white; padding: 12px 24px; font-size: 18px; font-weight: bold; border-radius: 8px; margin: 5px; cursor: pointer; display: none;">Zagraj Ponownie</button>
        <button id="btn-right" style="background: #3b82f6; border: none; color: white; padding: 12px 24px; font-size: 18px; font-weight: bold; border-radius: 8px; margin: 5px; cursor: pointer; transition: 0.2s;">PRAWO ▶</button>
    </div>
</div>

<script>
(function() {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('score-val');
    const livesEl = document.getElementById('lives-val');
    const btnLeft = document.getElementById('btn-left');
    const btnRight = document.getElementById('btn-right');
    const btnRestart = document.getElementById('btn-restart');

    let score = 0;
    let lives = 3;
    let gameOver = false;
    
    // Gracz
    const basket = {
        x: 175,
        y: 370,
        width: 60,
        height: 15,
        speed: 25
    };

    // Obiekty spadające
    let items = [];
    const itemSpeedBase = 2.5;
    let itemSpawnRate = 0.02; // Szansa na spawn w klatce

    function spawnItem() {
        const types = ['star', 'star', 'star', 'bomb']; // 75% szans na gwiazdkę, 25% na bombę
        const type = types[Math.floor(Math.random() * types.length)];
        items.push({
            x: Math.random() * (canvas.width - 20) + 10,
            y: 0,
            r: 10,
            type: type,
            speed: itemSpeedBase + Math.random() * 2
        });
    }

    // Obsługa klawiatury
    document.addEventListener('keydown', (e) => {
        if (gameOver) return;
        if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') {
            basket.x = Math.max(0, basket.x - basket.speed);
        }
        if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') {
            basket.x = Math.min(canvas.width - basket.width, basket.x + basket.speed);
        }
    });

    // Obsługa przycisków dotykowych/ekranowych
    btnLeft.addEventListener('click', () => {
        if (!gameOver) basket.x = Math.max(0, basket.x - basket.speed);
    });
    btnRight.addEventListener('click', () => {
        if (!gameOver) basket.x = Math.min(canvas.width - basket.width, basket.x + basket.speed);
    });
    btnRestart.addEventListener('click', resetGame);

    function resetGame() {
        score = 0;
        lives = 3;
        items = [];
        gameOver = false;
        scoreEl.innerText = score;
        livesEl.innerText = lives;
        btnRestart.style.display = 'none';
        btnLeft.style.display = 'inline-block';
        btnRight.style.display = 'inline-block';
        update();
    }

    function drawBasket() {
        ctx.fillStyle = '#6366f1';
        ctx.beginPath();
        ctx.roundRect(basket.x, basket.y, basket.width, basket.height, 5);
        ctx.fill();
        
        // Górna krawędź koszyka
        ctx.fillStyle = '#818cf8';
        ctx.fillRect(basket.x, basket.y, basket.width, 4);
    }

    function drawItems() {
        items.forEach(item => {
            ctx.beginPath();
            if (item.type === 'star') {
                // Rysowanie gwiazdki
                ctx.fillStyle = '#fbbf24';
                ctx.arc(item.x, item.y, item.r, 0, Math.PI * 2);
                ctx.shadowColor = '#fbbf24';
                ctx.shadowBlur = 10;
            } else {
                // Rysowanie bomby
                ctx.fillStyle = '#f87171';
                ctx.arc(item.x, item.y, item.r, 0, Math.PI * 2);
                ctx.shadowColor = '#f87171';
                ctx.shadowBlur = 10;
            }
            ctx.fill();
            ctx.shadowBlur = 0; // Reset blasku
        });
    }

    function update() {
        if (gameOver) return;

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Spawn nowych elementów
        if (Math.random() < itemSpawnRate) {
            spawnItem();
        }

        // Ruch i kolizje
        for (let i = items.length - 1; i >= 0; i--) {
            const item = items[i];
            item.y += item.speed;

            // Kolizja z koszykiem
            if (item.y + item.r >= basket.y && 
                item.x >= basket.x && 
                item.x <= basket.x + basket.width) {
                
                if (item.type === 'star') {
                    score += 10;
                    scoreEl.innerText = score;
                    // Przyspieszenie z poziomem punktów
                    itemSpawnRate = 0.02 + (score * 0.0001);
                } else {
                    lives--;
                    livesEl.innerText = lives;
                    if (lives <= 0) {
                        gameOver = true;
                    }
                }
                items.splice(i, 1);
                continue;
            }

            // Wypadnięcie poza ekran
            if (item.y - item.r > canvas.height) {
                if (item.type === 'star') {
                    lives--;
                    livesEl.innerText = lives;
                    if (lives <= 0) {
                        gameOver = true;
                    }
                }
                items.splice(i, 1);
            }
        }

        drawBasket();
        drawItems();

        if (gameOver) {
            ctx.fillStyle = 'rgba(15, 23, 42, 0.85)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            ctx.fillStyle = '#f87171';
            ctx.font = 'bold 28px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('KONIEC GRY 👾', canvas.width / 2, canvas.height / 2 - 20);

            ctx.fillStyle = '#fff';
            ctx.font = '20px sans-serif';
            ctx.fillText('Twój wynik: ' + score, canvas.width / 2, canvas.height / 2 + 20);
            
            btnRestart.style.display = 'inline-block';
            btnLeft.style.display = 'none';
            btnRight.style.display = 'none';
        } else {
            requestAnimationFrame(update);
        }
    }

    // Start gry
    update();
})();
</script>
"""

display(HTML(game_html))
