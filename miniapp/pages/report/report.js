const api = require('../../utils/api')

Page({
  data: {
    report: null,
    loading: false
  },

  onShow() {
    this.loadLatestReport()
  },

  async loadLatestReport() {
    try {
      const res = await api.getLatestReport()
      if (res.data) {
        this.setData({ report: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async generateReport() {
    this.setData({ loading: true })
    try {
      const res = await api.generateReport()
      this.setData({ report: res.data })
      wx.showToast({ title: '报告生成成功', icon: 'success' })
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  }
})
