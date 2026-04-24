// Login + register flow
(() => {
  const form = document.getElementById('auth-form');
  const submitBtn = document.getElementById('submit-btn');
  const errorMsg = document.getElementById('error-msg');
  const nameField = document.getElementById('name-field');
  const tabLogin = document.getElementById('tab-login');
  const tabRegister = document.getElementById('tab-register');

  let mode = new URLSearchParams(location.search).get('mode') === 'register' ? 'register' : 'login';

  function render() {
    if (mode === 'login') {
      tabLogin.classList.add('tab-active');
      tabRegister.classList.remove('tab-active');
      nameField.classList.add('hidden');
      submitBtn.textContent = 'Log in';
    } else {
      tabRegister.classList.add('tab-active');
      tabLogin.classList.remove('tab-active');
      nameField.classList.remove('hidden');
      submitBtn.textContent = 'Create account';
    }
    errorMsg.classList.add('hidden');
  }

  tabLogin.addEventListener('click', () => { mode = 'login'; render(); });
  tabRegister.addEventListener('click', () => { mode = 'register'; render(); });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorMsg.classList.add('hidden');
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const display_name = document.getElementById('display_name').value.trim();

    try {
      if (mode === 'register') {
        const r = await fetch('/api/auth/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password, display_name }),
        });
        if (!r.ok) throw new Error((await r.json()).detail || 'Registration failed');
      }

      const r2 = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      if (!r2.ok) throw new Error((await r2.json()).detail || 'Login failed');
      const { access_token } = await r2.json();
      localStorage.setItem('mm_token', access_token);
      localStorage.setItem('mm_email', email);
      location.href = '/app';
    } catch (err) {
      errorMsg.textContent = err.message;
      errorMsg.classList.remove('hidden');
    }
  });

  render();
})();
