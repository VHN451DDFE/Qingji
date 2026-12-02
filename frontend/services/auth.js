const TOKEN_KEY = 'qingji_token'
const USER_KEY = 'qingji_user'

export function getToken() {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

export function getUser() {
  return uni.getStorageSync(USER_KEY) || null
}

export function saveSession(session) {
  uni.setStorageSync(TOKEN_KEY, session.access_token)
  uni.setStorageSync(USER_KEY, session.user)
}

export function clearSession() {
  uni.removeStorageSync(TOKEN_KEY)
  uni.removeStorageSync(USER_KEY)
}
