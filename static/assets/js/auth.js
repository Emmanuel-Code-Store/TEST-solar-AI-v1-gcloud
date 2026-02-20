document.addEventListener('DOMContentLoaded', function () {
    // Form Elements
    const loginForm = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    const forgotPasswordForm = document.getElementById('forgotPasswordForm');
    const otpForm = document.getElementById('otpForm');
    const resetPasswordForm = document.getElementById('resetPasswordForm');
    const successMessage = document.getElementById('successMessage');
    // Navigation Links
    const resendOtpLink = document.getElementById('resendOtpLink');

    function showToast(type, message) {
        let icon;
        let title;

        switch (type) {
            case 'success':
                icon = 'success';
                title = 'Success!';
                break;
            case 'warning':
                icon = 'warning';
                title = 'Warning!';
                break;
            case 'error':
                icon = 'error';
                title = 'Error!';
                break;
            default:
                icon = 'info';
                title = 'Info';
                break;
        }

        Swal.fire({
            title: title,
            text: message,
            icon: icon,
            confirmButtonText: 'OK',
            backdrop: false,
            toast: true,
            position: 'top-end',
            timer: 3000,
            showConfirmButton: false
        });
    }

    // Password toggle functionality
    const togglePasswordButtons = document.querySelectorAll('.toggle-password');
    togglePasswordButtons.forEach(button => {
        button.addEventListener('click', function () {
            const input = this.previousElementSibling;
            const type = input.getAttribute('type') === 'password' ? 'text' : 'password';
            input.setAttribute('type', type);
            this.classList.toggle('fa-eye');
            this.classList.toggle('fa-eye-slash');
        });
    });
    // Form validation functions
    function validateEmail(email) {
        const re = /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
        return re.test(String(email).toLowerCase());
    }
    function validatePassword(password) {
        const re = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,}$/;
        return re.test(password);
    }
    function validateConfirmPassword(password, confirmPassword) {
        return password === confirmPassword;
    }
    function validateName(name) {
        return name.trim().length >= 3;
    }
    function validateUsername(username) {
        return username.trim().length >= 3;
    }
    if (loginForm) {
        loginForm.addEventListener('submit', async function (e) {
            e.preventDefault();

            const usernameInput = document.getElementById('loginUsername');
            const passwordInput = document.getElementById('loginPassword');
            const usernameError = document.getElementById('loginUsernameError');
            const passwordError = document.getElementById('loginPasswordError');

            usernameError.textContent = '';
            passwordError.textContent = '';

            const username = usernameInput.value.trim();
            const password = passwordInput.value;

            let isValid = true;

            if (!username) {
                usernameError.textContent = 'Email or username is required';
                isValid = false;
            } else if (!validateEmail(username) && !validateUsername(username)) {
                usernameError.textContent = 'Please enter a valid email or username';
                isValid = false;
            }

            if (!password) {
                passwordError.textContent = 'Password is required';
                isValid = false;
            }

            if (!isValid) return;

            try {
                const response = await fetch('/api/v1/auth/token', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password }),
                });

                const data = await response.json();

                if (response.ok) {
                    showToast('info', 'Login Successful!');
                    window.location.href = '/analyse';
                    loginForm.reset();
                } else {
                    const detail = data.detail || 'Login failed';
                    if (detail === 'Incorrect username or password') {
                        usernameError.textContent = detail;
                        passwordError.textContent = detail;
                    } else {
                        showToast('error', `Login failed: ${detail}`);
                    }
                }
            } catch (error) {
                console.error('Login error:', error);
                showToast('error', 'An error occurred during login');
            }
        });
    }


    // Signup form validation
    if (signupForm) {
        signupForm.addEventListener('submit', async function (e) {
            e.preventDefault();
            let isValid = true;
            const nameInput = document.getElementById('signupName');
            const usernameInput = document.getElementById('signupUsername');
            const emailInput = document.getElementById('signupEmail');
            const passwordInput = document.getElementById('signupPassword');
            const confirmPasswordInput = document.getElementById('signupConfirmPassword');
            const nameError = document.getElementById('signupNameError');
            const usernameError = document.getElementById('signupUsernameError');
            const emailError = document.getElementById('signupEmailError');
            const passwordError = document.getElementById('signupPasswordError');
            const confirmPasswordError = document.getElementById('signupConfirmPasswordError');

            nameError.textContent = '';
            usernameError.textContent = '';
            emailError.textContent = '';
            passwordError.textContent = '';
            confirmPasswordError.textContent = '';

            const fullname = nameInput.value;
            const username = usernameInput.value;
            const email = emailInput.value;
            const password = passwordInput.value;
            const confirmPassword = confirmPasswordInput.value;

            if (!fullname.trim()) {
                nameError.textContent = 'Fullname is required';
                isValid = false;
            } else if (!validateName(username)) {
                nameError.textContent = 'Fullname must be at least 3 characters';
                isValid = false;
            }

            if (!username.trim()) {
                usernameError.textContent = 'Username is required';
                isValid = false;
            } else if (!validateUsername(username)) {
                usernameError.textContent = 'Username must be at least 3 characters';
                isValid = false;
            }

            if (!email.trim()) {
                emailError.textContent = 'Email is required';
                isValid = false;
            } else if (!validateEmail(email)) {
                emailError.textContent = 'Please enter a valid email';
                isValid = false;
            }

            if (!password) {
                passwordError.textContent = 'Password is required';
                isValid = false;
            } else if (!validatePassword(password)) {
                passwordError.textContent = 'Password must be at least 8 characters, with uppercase, lowercase, and a number';
                isValid = false;
            }

            if (!confirmPassword) {
                confirmPasswordError.textContent = 'Please confirm your password';
                isValid = false;
            } else if (password !== confirmPassword) {
                confirmPasswordError.textContent = 'Passwords do not match';
                isValid = false;
            }

            if (isValid) {
                try {
                    const response = await fetch('/api/v1/auth/users', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            fullname: fullname,
                            username: username,
                            password: password,
                            email: email,
                        }),
                    });

                    if (response.ok) {
                        showToast('success', 'Account created successfully! Please log in.');
                        signupForm.reset();
                        window.location.href = '/static/index.html';
                    } else {
                        const errorData = await response.json();
                        showToast('error', `Signup failed: ${errorData.detail}`);
                    }
                } catch (error) {
                    console.error("Signup error:", error);
                    showToast('error', 'An error occurred during signup');
                }
            }
        });
    }

    // Forgot Password form validation
    if (forgotPasswordForm) {
        forgotPasswordForm.addEventListener('submit', function (e) {
            // e.preventDefault();
            let isValid = true;
            const email = document.getElementById('resetEmail');
            const emailError = document.getElementById('resetEmailError');
            if (!email.value.trim()) {
                emailError.textContent = 'Email is required';
                isValid = false;
            } else if (!validateEmail(email.value)) {
                emailError.textContent = 'Please enter a valid email';
                isValid = false;
            } else {
                emailError.textContent = '';
            }
            if (isValid) {
                localStorage.setItem('userEmail', email.value);
                generateOTP();
                window.location.href = '/static/otp.html';
                startOtpTimer();
            }
        });
    }
    let generatedOTP = '';
    let timerInterval;

    function generateOTP() {
        generatedOTP = Math.floor(100000 + Math.random() * 900000).toString();
        console.log('Generated OTP:', generatedOTP);
    }

    function startOtpTimer() {
        let timeLeft = 300;
        const timerDisplay = document.getElementById('timer');
        clearInterval(timerInterval);
        function updateTimer() {
            const minutes = Math.floor(timeLeft / 60);
            const seconds = timeLeft % 60;
            timerDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                timerDisplay.textContent = '00:00';
                const otpError = document.getElementById('otpError');
                otpError.textContent = 'OTP has expired. Please request a new one.';
                otpForm.querySelector('button[type="submit"]').disabled = true;
            }
            timeLeft--;
        }
        updateTimer();
        timerInterval = setInterval(updateTimer, 1000);
    }
    if (resendOtpLink) {
        resendOtpLink.addEventListener('click', function (e) {
            // e.preventDefault();
            generateOTP();
            startOtpTimer();
            otpForm.querySelector('button[type="submit"]').disabled = false;
            document.getElementById('otpError').textContent = '';
            const otpInputs = document.querySelectorAll('.otp-input');
            otpInputs.forEach(input => {
                input.value = '';
            });
            otpInputs[0].focus();
            alert('New OTP has been sent to your email!');
        });
    }
    const otpInputs = document.querySelectorAll('.otp-input');
    otpInputs.forEach((input, index) => {
        input.addEventListener('input', function () {
            if (this.value.length === this.maxLength && index < otpInputs.length - 1) {
                otpInputs[index + 1].focus();
            }
        });
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Backspace' && !this.value && index > 0) {
                otpInputs[index - 1].focus();
            }
        });
    });
    if (otpForm) {
        otpForm.addEventListener('submit', function (e) {
            // e.preventDefault();
            let enteredOTP = '';
            otpInputs.forEach(input => {
                enteredOTP += input.value;
            });
            const otpError = document.getElementById('otpError');
            if (enteredOTP.length !== 6) {
                otpError.textContent = 'Please enter all digits of the OTP';
                return;
            }
            if (enteredOTP === generatedOTP) {
                otpError.textContent = '';
                showForm(resetPasswordForm);
            } else {
                otpError.textContent = 'Invalid OTP. Please try again.';
            }
        });
    }

    // Reset Password form validation
    if (resetPasswordForm) {
        resetPasswordForm.addEventListener('submit', async function (e) {
            // e.preventDefault();
            let isValid = true;
            const password = document.getElementById('newPassword');
            const passwordError = document.getElementById('newPasswordError');
            if (!password.value) {
                passwordError.textContent = 'Password is required';
                isValid = false;
            } else if (!validatePassword(password.value)) {
                passwordError.textContent = 'Password must be at least 8 characters, with uppercase, lowercase, and a number';
                isValid = false;
            } else {
                passwordError.textContent = '';
            }
            const confirmPassword = document.getElementById('confirmNewPassword');
            const confirmPasswordError = document.getElementById('confirmNewPasswordError');
            if (!confirmPassword.value) {
                confirmPasswordError.textContent = 'Please confirm your password';
                isValid = false;
            } else if (!validateConfirmPassword(password.value, confirmPassword.value)) {
                confirmPasswordError.textContent = 'Passwords do not match';
                isValid = false;
            } else {
                confirmPasswordError.textContent = '';
            }
            if (isValid) {
                try {
                    const response = await fetch('/api/v1/auth/reset-password', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            email: email,
                        }),
                    });

                    if (response.ok) {
                        showToast('success', 'Your password has been reset successfully. You can now login with your new password.');
                        resetPasswordForm.reset();
                        const successMessageText = document.getElementById('successMessageText');
                        successMessageText.textContent = 'Your password has been reset successfully. You can now login with your new password.';
                        showForm(successMessage);
                        localStorage.removeItem('userEmail');
                        generatedOTP = '';
                        otpForm.reset();
                        window.location.href = '/static/index.html';
                    } else {
                        const errorData = await response.json();
                        showToast('error', `Password Reset failed: ${errorData.detail}`);
                    }
                } catch (error) {
                    console.error("Signup error:", error);
                    showToast('error', 'An error occurred during signup');
                }

            }
        });
    }
});