import { getApiBaseUrl } from './config.js'
import { clearSession, getToken } from './auth.js'

export function request(path, options = {}) {
  const apiBaseUrl = getApiBaseUrl()
  if (!/^https:\/\/[^/]+/i.test(apiBaseUrl)) {
    return Promise.reject(new Error('请先在 frontend/services/config.js 配置 HTTPS API 地址'))
  }

  return new Promise((resolve, reject) => {
    const header = { 'Content-Type': 'application/json' }
    const token = getToken()
    if (token) header.Authorization = `Bearer ${token}`

    uni.request({
      url: `${apiBaseUrl.replace(/\/$/, '')}/api/v1${path}`,
      method: options.method || 'GET',
      data: options.data,
      header,
      timeout: 15000,
      success(response) {
        const body = response.data || {}
        if (response.statusCode >= 200 && response.statusCode < 300 && body.code === 0) {
          resolve(body.data)
          return
        }
        if (response.statusCode === 401) clearSession()
        const message = typeof body.message === 'string'
          ? body.message
          : `API 返回 HTTP ${response.statusCode}，请检查后端部署和 API 路径`
        reject(new Error(message))
      },
      fail(error) {
        const detail = error && typeof error.errMsg === 'string' ? error.errMsg : ''
        if (detail.includes('url not in domain list')) {
          reject(new Error(`微信公众平台尚未配置合法请求域名：${apiBaseUrl}`))
          return
        }
        const reason = detail ? `（${detail}）` : ''
        reject(new Error(`无法连接 HTTPS API ${apiBaseUrl}${reason}。请确认该域名的 HTTPS 服务已部署并可访问`))
      }
    })
  })
}
