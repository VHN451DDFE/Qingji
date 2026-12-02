import { request } from './request.js'
import { saveSession } from './auth.js'

export function login() {
  return new Promise((resolve, reject) => {
    uni.login({
      provider: 'weixin',
      success(result) {
        if (!result.code) {
          reject(new Error('微信未返回登录凭证'))
          return
        }
        request('/auth/wechat-login', { method: 'POST', data: { code: result.code } })
          .then(session => {
            saveSession(session)
            resolve(session.user)
          })
          .catch(reject)
      },
      fail() {
        reject(new Error('微信登录失败'))
      }
    })
  })
}

export function currentUser() {
  return request('/users/me')
}

export function deleteAccount() {
  return request('/users/me', { method: 'DELETE' })
}
