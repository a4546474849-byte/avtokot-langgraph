document.addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('mainButton');
    const counterElement = document.getElementById('clickCounter');
    let clickCount = 0;

    button.addEventListener('click', () => {
        clickCount++;
        button.textContent = `Нажато ${clickCount} раз(а)`;
        counterElement.textContent = `Кликов: ${clickCount}`;
        
        // Анимация при нажатии
        button.classList.add('clicked');
        setTimeout(() => {
            button.classList.remove('clicked');
        }, 150);
    });

    // Поддержка клавиатурной навигации
    button.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            button.click();
        }
    });
});