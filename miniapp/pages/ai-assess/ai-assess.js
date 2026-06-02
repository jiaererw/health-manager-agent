const api = require('../../utils/api')

Page({
  data: {
    latestHealth: null,
    result: null,
    resultLevelClass: '',
    scoreColor: '#5A885A',
    loading: false
  },

  onShow() {
    this.loadLatestHealth()
  },

  async loadLatestHealth() {
    try {
      const res = await api.getLatestHealth()
      if (res.data) {
        this.setData({ latestHealth: res.data, result: null })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async handleAssess() {
    const h = this.data.latestHealth
    if (!h) {
      wx.showToast({ title: '请先录入健康数据', icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      const app = getApp()
      const user = app.globalData.userInfo || {}
      const res = await api.predict({
        age: user.age || 25,
        bmi: parseFloat(h.bmi) || 22,
        systolic_bp: h.systolic_bp || 120,
        blood_sugar: parseFloat(h.blood_sugar) || 5.0,
        heart_rate: h.heart_rate || 72,
        medical_history: h.medical_history && h.medical_history !== '无' ? 1 : 0,
        health_record_id: h.id
      })

      const level = res.data.health_level
      let levelClass = 'health', scoreColor = '#5A885A'
      if (level === '一般') { levelClass = 'normal'; scoreColor = '#5A7688' }
      else if (level === '风险') { levelClass = 'risk'; scoreColor = '#AD8E50' }
      else if (level === '高危') { levelClass = 'danger'; scoreColor = '#AD645E' }

      this.setData({ result: res.data, resultLevelClass: levelClass, scoreColor })
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  },

  goHealthForm() {
    wx.navigateTo({ url: '/pages/health-form/health-form' })
  }
})
