// Authentication JavaScript

document.addEventListener('DOMContentLoaded', function () {
  // Get forms
  const signupForm = document.getElementById('signupForm');
  const loginForm = document.getElementById('loginForm');

  // Handle signup form submission
  if (signupForm) {
    signupForm.addEventListener('submit', function (e) {
      e.preventDefault();
      handleSignup();
    });

    // Username availability check with debounce
    const usernameInput = document.getElementById('username');
    if (usernameInput) {
      let timeout;
      usernameInput.addEventListener('input', function () {
        clearTimeout(timeout);
        timeout = setTimeout(() => checkUsername(this.value), 500);
      });
    }
  }

  // Handle login form submission
  if (loginForm) {
    loginForm.addEventListener('submit', function (e) {
      e.preventDefault();
      handleLogin();
    });
  }
});

async function handleSignup() {
  // Get form values
  const email = document.getElementById('email').value.trim();
  const username = document.getElementById('username').value.trim();
  const firstName = document.getElementById('firstName').value.trim();
  const lastName = document.getElementById('lastName').value.trim();
  const dateOfBirth = document.getElementById('dateOfBirth').value;
  const gender = document.querySelector('input[name="gender"]:checked')?.value || '';
  const password = document.getElementById('password').value;
  const confirmPassword = document.getElementById('confirmPassword').value;
  const terms = document.getElementById('terms').checked;

  // Reset errors
  clearErrors();

  // Validate fields
  let hasError = false;
  if (!validateEmail(email)) {
    showError('emailError', 'Please enter a valid email');
    hasError = true;
  }
  if (username.length < 3) {
    showError('usernameError', 'Username must be at least 3 characters');
    hasError = true;
  }
  if (password.length < 8) {
    showError('passwordError', 'Password must be at least 8 characters');
    hasError = true;
  }
  if (password !== confirmPassword) {
    showError('confirmPasswordError', 'Passwords do not match');
    hasError = true;
  }
  if (!terms) {
    alert('Please accept the terms and conditions');
    hasError = true;
  }

  if (hasError) return;

  // Prepare user data for API
  const userData = {
    email,
    password,
    // Additional fields can be added to profile later
    username,
    first_name: firstName,
    last_name: lastName,
    date_of_birth: dateOfBirth,
    gender
  };

  try {
    // Show loading state
    const submitBtn = document.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Creating account...';

    // Call API
    const response = await API.signup(userData);

    // Store user data locally for quick access
    localStorage.setItem('user', JSON.stringify(response.user));

    alert('Account created successfully!');
    window.location.href = 'app.html';
  } catch (error) {
    console.error('Signup error:', error);
    alert(error.message || 'Failed to create account. Please try again.');

    // Reset button
    const submitBtn = document.querySelector('button[type="submit"]');
    submitBtn.disabled = false;
    submitBtn.textContent = 'Create Account';
  }
}

async function handleLogin() {
  const email = document.getElementById('email').value.trim();
  const password = document.getElementById('password').value;

  clearErrors();

  if (!validateEmail(email)) {
    showError('emailError', 'Please enter a valid email');
    return;
  }
  if (!password) {
    showError('passwordError', 'Password is required');
    return;
  }

  try {
    // Show loading state
    const submitBtn = document.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Logging in...';

    // Call API
    const response = await API.login(email, password);

    // Store user data locally for quick access
    localStorage.setItem('user', JSON.stringify(response.user));

    alert('Login successful!');
    window.location.href = 'app.html';
  } catch (error) {
    console.error('Login error:', error);
    showError('passwordError', error.message || 'Invalid email or password');

    // Reset button
    const submitBtn = document.querySelector('button[type="submit"]');
    submitBtn.disabled = false;
    submitBtn.textContent = 'Log In';
  }
}

function checkUsername(username) {
  const taken = ['admin', 'user', 'test', 'shanti', 'om'];
  const errorEl = document.getElementById('usernameError');

  if (username.length < 3) {
    showError('usernameError', 'Username must be at least 3 characters');
  } else if (taken.includes(username.toLowerCase())) {
    showError('usernameError', 'Username is already taken');
  } else {
    errorEl.textContent = '✓ Available';
    errorEl.style.color = 'green';
  }
}

function showError(elementID, message) {
  const element = document.getElementById(elementID);
  if (element) {
    element.textContent = message;
    element.style.color = 'red';
  }
}

function clearErrors() {
  document.querySelectorAll('.error-text').forEach(el => {
    el.textContent = '';
  });
}

function validateEmail(email) {
  // Simple email regex for demonstration purposes
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}
