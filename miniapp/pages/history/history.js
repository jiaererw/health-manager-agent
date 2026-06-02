const api = require('../../utils/api')

Page({
  data: {
    records: [],
    startDate: '',
    endDate: '',
    page: 1,
    total: 0,
    loading: false
  },

  onShow() {
    this.loadRecords()
  },

  onPullDownRefresh() {
    this.loadRecords().then(() => wx.stopPullDownRefresh())
  },

  async loadRecords() {
    this.setData({ loading: true })
    try {
      const params = { page: 1, per_page: 50 }
      if (this.data.startDate) params.start_date = this.data.startDate
      if (this.data.endDate) params.end_date = this.data.endDate

      const res = await api.getHealthRecords(params)
      this.setData({ records: res.data.records, total: res.data.total })
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  },

  onStartChange(e) { this.setData({ startDate: e.detail.value }) },
  onEndChange(e) { this.setData({ endDate: e.detail.value }) },

  async deleteRecord(e) {
    const id = e.currentTarget.dataset.id
    const res = await new Promise((resolve) => {
      wx.showModal({
        title: '确认删除',
        content: '确定要删除这条记录吗？',
        success: resolve
      })
    })
    if (res.confirm) {
      try {
        await api.deleteHealthRecord(id)
        wx.showToast({ title: '删除成功', icon: 'success' })
        this.loadRecords()
      } catch (err) {
        console.error(err)
      }
    }
  },

  viewDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.showToast({ title: `记录ID: ${id}`, icon: 'none' })
  }
})
