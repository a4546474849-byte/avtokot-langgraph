let count = 0;

const button = document.getElementById('click-btn');
const counterSpan = document.getElementById('count');

button.addEventListener('click', () => {
  console.log('Button clicked!');
  count++;
  counterSpan.textContent = count;
});

document.body.setAttribute('data-theme', 'light');