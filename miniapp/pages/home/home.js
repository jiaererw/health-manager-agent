const api = require('../../utils/api')

Page({
  data: {
    greeting: '',
    username: '用户',
    initial: 'U',
    avatar: '',
    appBaseUrl: getApp().globalData.baseUrl,
    latestHealth: null,
    healthScore: '--',
    showAIMenu: false,
    mealPlan: null
  },

  onShow() {
    this.setGreeting()
    this.loadUserInfo()
    this.loadLatestHealth()
    this.loadMealPlan()
  },

  onPullDownRefresh() {
    this.loadLatestHealth().then(() => wx.stopPullDownRefresh())
  },

  setGreeting() {
    const h = new Date().getHours()
    let g = '早上好'
    if (h >= 12 && h < 18) g = '下午好'
    else if (h >= 18) g = '晚上好'
    this.setData({ greeting: g })
  },

  loadUserInfo() {
    const user = getApp().globalData.userInfo
    if (user) {
      this.setData({
        username: user.username,
        initial: user.username.charAt(0).toUpperCase(),
        avatar: user.avatar || ''
      })
    }
  },

  async loadLatestHealth() {
    try {
      const res = await api.getLatestHealth()
      if (res.data) {
        const d = res.data
        let score = 0
        const bmi = parseFloat(d.bmi)
        const sys = parseFloat(d.systolic_bp)
        const dia = parseFloat(d.diastolic_bp)
        const hr = parseFloat(d.heart_rate)
        const bs = parseFloat(d.blood_sugar)

        if (bmi >= 18.5 && bmi <= 24) score += 25
        else if (bmi) score += 10
        if (sys >= 90 && sys <= 140 && dia >= 60 && dia <= 90) score += 25
        else if (sys) score += 10
        if (hr >= 60 && hr <= 100) score += 25
        else if (hr) score += 10
        if (bs >= 3.9 && bs <= 6.1) score += 25
        else if (bs) score += 10

        this.setData({ latestHealth: d, healthScore: score })
        this.drawRing(score)
      }
    } catch (err) {
      console.error(err)
    }
  },

  async loadMealPlan() {
    if (getApp().globalData.isGuest) return
    try {
      const res = await api.getMealPlan()
      if (res.data) {
        this.setData({ mealPlan: res.data })
      } else {
        this.setData({ mealPlan: null })
      }
    } catch (err) {
      console.error('Load meal plan failed:', err)
    }
  },

  drawRing(score) {
    const query = wx.createSelectorQuery()
    query.select('#healthRing').fields({ node: true, size: true }).exec((res) => {
      if (!res || !res[0]) return
      const canvas = res[0].node
      const ctx = canvas.getContext('2d')
      const dpr = wx.getSystemInfoSync().pixelRatio
      const size = res[0].width
      canvas.width = size * dpr
      canvas.height = size * dpr
      ctx.scale(dpr, dpr)

      const cx = size / 2
      const cy = size / 2
      const r = size / 2 - 12
      const lw = 8

      ctx.clearRect(0, 0, size, size)

      // Track ring
      ctx.beginPath()
      ctx.arc(cx, cy, r, 0, Math.PI * 2)
      ctx.strokeStyle = 'rgba(0,0,0,0.04)'
      ctx.lineWidth = lw
      ctx.lineCap = 'round'
      ctx.stroke()

      if (score === 0) return

      // Progress arc
      const angle = (score / 100) * Math.PI * 2 - Math.PI / 2
      ctx.beginPath()
      ctx.arc(cx, cy, r, -Math.PI / 2, angle)
      ctx.strokeStyle = '#847566'
      ctx.lineWidth = lw
      ctx.lineCap = 'round'
      ctx.stroke()

      // Glow arc (thin overlay)
      ctx.beginPath()
      ctx.arc(cx, cy, r, -Math.PI / 2, angle)
      ctx.strokeStyle = 'rgba(132,117,102,0.18)'
      ctx.lineWidth = lw + 8
      ctx.lineCap = 'round'
      ctx.stroke()
    })
  },

  goAIAssess() {
    this.setData({ showAIMenu: false })
    wx.navigateTo({ url: '/pages/ai-assess/ai-assess' })
  },
  goMedication() {
    this.setData({ showAIMenu: false })
    wx.navigateTo({ url: '/pages/medication/medication' })
  },
  goDiet() {
    this.setData({ showAIMenu: false })
    wx.navigateTo({ url: '/pages/diet/diet' })
  },
  goFoodScan() {
    this.setData({ showAIMenu: false })
    wx.navigateTo({ url: '/pages/food-scan/food-scan' })
  },
  toggleAIMenu() { this.setData({ showAIMenu: true }) },
  closeAIMenu() {
    this.setData({ showAIMenu: false })
    if (this.data.latestHealth) {
      setTimeout(() => this.drawRing(this.data.healthScore), 100)
    }
  },
  goHealthForm() { wx.navigateTo({ url: '/pages/health-form/health-form' }) },
  goReport() { wx.navigateTo({ url: '/pages/report/report' }) },
  goTrends() { wx.switchTab({ url: '/pages/trends/trends' }) },
  goHistory() { wx.switchTab({ url: '/pages/history/history' }) },
  goReminder() { wx.navigateTo({ url: '/pages/reminder/reminder' }) },
  goProfile() { wx.switchTab({ url: '/pages/profile/profile' }) }
})
