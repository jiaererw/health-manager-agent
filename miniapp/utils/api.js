const app = getApp()

const request = (url, options = {}) => {
  const token = wx.getStorageSync('token') || app.globalData.token

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${app.globalData.baseUrl}${url}`,
      method: options.method || 'GET',
      data: options.data || {},
      timeout: 10000,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else if (res.statusCode === 401) {
          if (app.globalData.isGuest) {
            reject(res.data)
          } else {
            app.clearAuth()
            wx.reLaunch({ url: '/pages/intro/intro' })
            reject(res.data)
          }
        } else {
          wx.showToast({ title: res.data.message || '请求失败', icon: 'none' })
          reject(res.data)
        }
      },
      fail: (err) => {
        if (!app.globalData.isGuest) {
          wx.showToast({ title: '网络异常，请检查连接', icon: 'none' })
        }
        reject(err)
      }
    })
  })
}

module.exports = {
  // 认证
  login: (data) => request('/api/auth/login', { method: 'POST', data }),
  register: (data) => request('/api/auth/register', { method: 'POST', data }),
  sendSmsCode: (phone) => request('/api/auth/sms/send', { method: 'POST', data: { phone } }),
  smsLogin: (phone, code) => request('/api/auth/sms/login', { method: 'POST', data: { phone, code } }),
  wechatLogin: (code, userInfo) => request('/api/auth/wx-login', { method: 'POST', data: { code, userInfo } }),
  phoneLogin: (encryptedData, iv) => request('/api/auth/phone-login', { method: 'POST', data: { encryptedData, iv } }),
  getProfile: () => request('/api/user/profile'),
  updateProfile: (data) => request('/api/user/profile', { method: 'PUT', data }),
  uploadAvatar: (filePath) => {
    const token = wx.getStorageSync('token') || app.globalData.token
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${app.globalData.baseUrl}/api/user/avatar`,
        filePath,
        name: 'file',
        timeout: 30000,
        header: {
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: (res) => {
          if (res.statusCode === 200) {
            resolve(JSON.parse(res.data))
          } else {
            try {
              const data = JSON.parse(res.data)
              wx.showToast({ title: data.message || '上传失败', icon: 'none' })
              reject(data)
            } catch (e) {
              wx.showToast({ title: '上传失败', icon: 'none' })
              reject(res)
            }
          }
        },
        fail: (err) => {
          wx.showToast({ title: '网络异常，请检查连接', icon: 'none' })
          reject(err)
        }
      })
    })
  },

  // 健康数据
  getLatestHealth: () => request('/api/health/latest'),
  getHealthRecords: (params) => request('/api/health/records', { data: params }),
  addHealthRecord: (data) => request('/api/health/records', { method: 'POST', data }),
  deleteHealthRecord: (id) => request(`/api/health/records/${id}`, { method: 'DELETE' }),
  getTrends: (days) => request(`/api/health/trends?days=${days || 30}`),

  // AI
  predict: (data) => request('/api/ai/predict', { method: 'POST', data }),
  getAIHistory: () => request('/api/ai/history'),

  // 报告
  generateReport: () => request('/api/report/generate', { method: 'POST' }),
  getLatestReport: () => request('/api/report/latest'),
  getReportHistory: () => request('/api/report/history'),

  // 提醒
  getReminders: () => request('/api/reminder'),
  updateReminders: (data) => request('/api/reminder', { method: 'PUT', data }),

  // 健康检查
  healthCheck: () => request('/api/health-check'),

  // AI用药助手
  searchMedication: (keyword) => request(`/api/medication/search?keyword=${encodeURIComponent(keyword)}`),
  getMedicationDetail: (id) => request(`/api/medication/detail/${id}`),
  getHotMedications: () => request('/api/medication/hot'),

  // AI饮食规划师
  generateDietPlan: (data) => request('/api/diet/plan', { method: 'POST', data }),
  generateWeeklyMenu: (data) => request('/api/diet/weekly-menu', { method: 'POST', data }),
  getMealPlan: () => request('/api/diet/meal-plan'),
  syncMealPlan: (data) => request('/api/diet/meal-plan/sync', { method: 'POST', data }),

  // AI拍照识别食物
  scanFood: (filePath) => {
    const token = wx.getStorageSync('token') || app.globalData.token
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${app.globalData.baseUrl}/api/food/scan`,
        filePath,
        name: 'file',
        timeout: 30000,
        header: {
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: (res) => {
          if (res.statusCode === 200) {
            resolve(JSON.parse(res.data))
          } else {
            try {
              const data = JSON.parse(res.data)
              wx.showToast({ title: data.message || '识别失败', icon: 'none' })
              reject(data)
            } catch (e) {
              wx.showToast({ title: '识别失败', icon: 'none' })
              reject(res)
            }
          }
        },
        fail: (err) => {
          wx.showToast({ title: '网络异常，请检查连接', icon: 'none' })
          reject(err)
        }
      })
    })
  }
}
