// Main App JavaScript

document.addEventListener('DOMContentLoaded', function () {
    // Check if user is logged in
    const user = localStorage.getItem('user');
    if (!user) {
        window.location.href = 'login.html';
        return;
    }

    // Initialize app
    initApp();
});

function initApp() {
    // Load user data
    const user = JSON.parse(localStorage.getItem('user'));
    console.log('Welcome back,', user.firstName);

    // Set up navigation
    setupNavigation();

    // Load matches
    loadDailyMatches();

    // Set up match actions
    setupMatchActions();

    // Start countdown timer
    startCountdown();
}

function setupNavigation() {
    // Handle nav clicks
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', function (e) {
            e.preventDefault();

            // Remove active class from all
            document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
            // Add active to clicked
            this.classList.add('active');

            // Show corresponding section
            const page = this.dataset.page;
            showPage(page);
        });
    });

    // User menu
    const userMenuBtn = document.getElementById('userMenuBtn');
    if (userMenuBtn) {
        userMenuBtn.addEventListener('click', function () {
            alert('User menu - Coming soon!');
        });
    }
}

function showPage(pageName) {
    // Hide all sections
    document.querySelectorAll('.page-section').forEach(section => {
        section.classList.remove('active');
    });

    // Show requested section
    const section = document.getElementById(pageName + 'Section');
    if (section) {
        section.classList.add('active');
    }
}

async function loadDailyMatches() {
    try {
        const data = await API.getDailyMatches();

        // Transform backend data to frontend format
        const matches = data.matches.map(match => {
            const profile = match.profile;
            return {
                user_id: profile.user_id,
                name: profile.name,
                age: profile.age,
                photo: profile.photos && profile.photos.length > 0 ?
                    `${API.baseURL}/uploads/${profile.photos[0]}` :
                    'https://via.placeholder.com/400x500',
                distance: 5, // Placeholder as backend doesn't return distance yet
                compatibility: Math.round(match.score * 100),
                bio: profile.bio,
                interests: profile.interests || [],
                reasons: [
                    'High compatibility score',
                    'Shared interests',
                    'Looking for similar things'
                ]
            };
        });

        window.currentMatches = matches;
        window.currentMatchIndex = 0;

        if (matches.length > 0) {
            displayMatch(matches[0]);
        } else {
            showNoMoreMatches();
        }

        // Update remaining count
        document.getElementById('remainingMatches').textContent = matches.length;

    } catch (error) {
        console.error('Failed to load matches:', error);
        // Fallback to dummy data if API fails (for demo purposes)
        // or just show error
        // alert('Could not load daily matches. Please try again later.');
    }
}

function displayMatch(match) {
    if (!match) {
        showNoMoreMatches();
        return;
    }

    document.getElementById('matchPhoto').src = match.photo;
    document.getElementById('matchName').textContent = `${match.name}, ${match.age}`;
    document.getElementById('matchBio').textContent = match.bio;

    // Update compatibility badge
    document.querySelector('.compatibility').textContent = match.compatibility + '%';

    // Update interests
    const interestsContainer = document.querySelector('.interests');
    interestsContainer.innerHTML = '';
    if (match.interests) {
        match.interests.forEach(interest => {
            const tag = document.createElement('span');
            tag.className = 'interest-tag';
            tag.textContent = interest;
            interestsContainer.appendChild(tag);
        });
    }

    // Update match reasons
    const reasonsList = document.querySelector('.match-reasons ul');
    reasonsList.innerHTML = '';
    if (match.reasons) {
        match.reasons.forEach(reason => {
            const li = document.createElement('li');
            li.textContent = reason;
            reasonsList.appendChild(li);
        });
    }
}

function setupMatchActions() {
    // Pass button
    document.getElementById('passBtn').addEventListener('click', async function () {
        const currentMatch = window.currentMatches[window.currentMatchIndex];
        if (!currentMatch) return;

        try {
            await API.matchAction(currentMatch.user_id, 'pass');
            nextMatch();
        } catch (error) {
            console.error('Error passing:', error);
            nextMatch(); // Proceed anyway
        }
    });

    // Like button
    document.getElementById('likeBtn').addEventListener('click', async function () {
        const currentMatch = window.currentMatches[window.currentMatchIndex];
        if (!currentMatch) return;

        try {
            const response = await API.matchAction(currentMatch.user_id, 'like');

            if (response.status === 'matched') {
                showMatchSuccess();
            } else {
                nextMatch();
            }
        } catch (error) {
            console.error('Error liking:', error);
            nextMatch(); // Proceed anyway
        }
    });

    // Super like button
    document.getElementById('superBtn').addEventListener('click', async function () {
        const currentMatch = window.currentMatches[window.currentMatchIndex];
        if (!currentMatch) return;

        try {
            // Treat super like as like for now
            const response = await API.matchAction(currentMatch.user_id, 'like');
            if (response.status === 'matched') {
                showMatchSuccess();
            } else {
                nextMatch();
            }
        } catch (error) {
            console.error('Error super liking:', error);
            nextMatch();
        }
    });

    // Icebreaker button
    document.getElementById('icebreaker').addEventListener('click', function () {
        const icebreakers = [
            "What's the most spontaneous thing you've ever done?",
            "If you could have dinner with anyone, who would it be?",
            "What's your idea of a perfect weekend?",
            "What's the best trip you've ever taken?"
        ];
        const random = icebreakers[Math.floor(Math.random() * icebreakers.length)];
        alert('Suggested icebreaker:\n\n' + random);
    });
}

function nextMatch() {
    window.currentMatchIndex++;
    if (window.currentMatches && window.currentMatchIndex < window.currentMatches.length) {
        displayMatch(window.currentMatches[window.currentMatchIndex]);

        // Update remaining count
        const remaining = window.currentMatches.length - window.currentMatchIndex;
        document.getElementById('remainingMatches').textContent = Math.max(0, remaining);
    } else {
        showNoMoreMatches();
        document.getElementById('remainingMatches').textContent = '0';
    }
}

function showMatchSuccess() {
    const modal = document.getElementById('matchModal');
    modal.style.display = 'flex';

    // Close modal
    document.querySelector('.close-modal').addEventListener('click', function () {
        modal.style.display = 'none';
        nextMatch();
    });

    // Keep browsing button
    document.querySelector('.match-success button.btn-outline').addEventListener('click', function () {
        modal.style.display = 'none';
        nextMatch();
    });
}

function showNoMoreMatches() {
    document.getElementById('currentMatch').style.display = 'none';
    const noMatches = document.createElement('div');
    noMatches.className = 'no-matches-message';
    noMatches.innerHTML = `
        <h2>That's all for today!</h2>
        <p>Come back tomorrow for 5 new quality matches.</p>
    `;

    // Check if message already exists
    if (!document.querySelector('.no-matches-message')) {
        document.getElementById('matchesSection').appendChild(noMatches);
    }
}

function startCountdown() {
    // Calculate time until midnight
    function updateCountdown() {
        const now = new Date();
        const tomorrow = new Date(now);
        tomorrow.setDate(tomorrow.getDate() + 1);
        tomorrow.setHours(0, 0, 0, 0);

        const diff = tomorrow - now;
        const hours = Math.floor(diff / (1000 * 60 * 60));
        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((diff % (1000 * 60)) / 1000);

        const resetTimeEl = document.getElementById('resetTime');
        if (resetTimeEl) {
            resetTimeEl.textContent =
                `${hours}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }
    }

    updateCountdown();
    setInterval(updateCountdown, 1000);
}