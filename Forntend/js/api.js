// API Service Layer

const API = {
    baseURL: 'http://localhost:5000/api',

    // Get stored token
    getToken() {
        return localStorage.getItem('authToken');
    },

    // Save token
    saveToken(token) {
        localStorage.setItem('authToken', token);
    },

    // Remove token
    removeToken() {
        localStorage.removeItem('authToken');
    },

    // Helper function for requests with authentication
    async request(endpoint, options = {}) {
        try {
            const token = this.getToken();
            const headers = {
                'Content-Type': 'application/json',
                ...options.headers
            };

            // Add Authorization header if token exists
            if (token) {
                headers['Authorization'] = `Bearer ${token}`;
            }

            const response = await fetch(this.baseURL + endpoint, {
                ...options,
                headers
            });

            const data = await response.json();

            if (!response.ok) {
                // Handle authentication errors
                if (response.status === 401) {
                    this.removeToken();
                    window.location.href = 'login.html';
                }
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    // Auth Endpoints
    async signup(userData) {
        const response = await this.request('/auth/signup', {
            method: 'POST',
            body: JSON.stringify(userData)
        });

        // Save token if signup successful
        if (response.token) {
            this.saveToken(response.token);
        }

        return response;
    },

    async login(email, password) {
        const response = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        // Save token if login successful
        if (response.token) {
            this.saveToken(response.token);
        }

        return response;
    },

    async getCurrentUser() {
        return this.request('/auth/me');
    },

    logout() {
        this.removeToken();
        localStorage.removeItem('user');
        window.location.href = 'login.html';
    },

    // Profile Endpoints
    async getPrompts() {
        return this.request('/profile/prompts');
    },

    async createProfile(profileData) {
        return this.request('/profile/create', {
            method: 'POST',
            body: JSON.stringify(profileData)
        });
    },

    async getMyProfile() {
        return this.request('/profile/me');
    },

    async updateProfile(profileData) {
        return this.request('/profile/update', {
            method: 'PUT',
            body: JSON.stringify(profileData)
        });
    },

    async uploadPhoto(formData) {
        const token = this.getToken();
        const response = await fetch(this.baseURL + '/profile/photos/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData // Don't set Content-Type for FormData
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Upload failed');
        }
        return data;
    },

    async deletePhoto(photoId) {
        return this.request('/profile/photos/delete', {
            method: 'DELETE',
            body: JSON.stringify({ photo_id: photoId })
        });
    },

    // Matches endpoints
    async getDailyMatches() {
        return this.request('/matches/daily');
    },

    async matchAction(targetUserId, action) {
        return this.request('/matches/action', {
            method: 'POST',
            body: JSON.stringify({
                target_user_id: targetUserId,
                action: action // 'like' or 'pass'
            })
        });
    },

    // Chat endpoints
    async getConversations() {
        return this.request('/chat/conversations');
    },

    async getChatThread(matchId) {
        return this.request(`/chat/thread/${matchId}`);
    },

    async sendMessage(matchId, message) {
        return this.request('/chat/send', {
            method: 'POST',
            body: JSON.stringify({
                match_id: matchId,
                message: message
            })
        });
    },

    // Health check
    async checkHealth() {
        return this.request('/health');
    }
};
