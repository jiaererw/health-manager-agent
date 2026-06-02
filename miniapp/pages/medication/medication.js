const api = require('../../utils/api')

Page({
  data: {
    keyword: '',
    hotMeds: [],
    searchResult: null,
    loading: false,
    showDetailPanel: false,
    detail: {}
  },

  onLoad() {
    this.loadHotMeds()
  },

  async loadHotMeds() {
    try {
      const res = await api.getHotMedications()
      this.setData({ hotMeds: res.data || [] })
    } catch (err) {
      console.error('Load hot medications failed:', err)
    }
  },

  onKeywordInput(e) {
    this.setData({ keyword: e.detail.value })
  },

  async doSearch() {
    const keyword = this.data.keyword.trim()
    if (!keyword) {
      wx.showToast({ title: '请输入药品名称', icon: 'none' })
      return
    }

    this.setData({ loading: true, searchResult: null })
    try {
      const res = await api.searchMedication(keyword)
      this.setData({ searchResult: res.data || [] })
    } catch (err) {
      console.error('Search medication failed:', err)
      this.setData({ searchResult: [] })
    } finally {
      this.setData({ loading: false })
    }
  },

  onHotTap(e) {
    const name = e.currentTarget.dataset.name
    this.setData({ keyword: name })
    this.doSearch()
  },

  async showDetail(e) {
    const id = e.currentTarget.dataset.id
    try {
      const res = await api.getMedicationDetail(id)
      this.setData({
        detail: res.data || {},
        showDetailPanel: true
      })
    } catch (err) {
      console.error('Get medication detail failed:', err)
    }
  },

  closeDetail() {
    this.setData({ showDetailPanel: false, detail: {} })
  }
})
