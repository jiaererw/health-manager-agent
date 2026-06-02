const api = require('../../utils/api')

Page({
  data: {
    imagePath: '',
    loading: false,
    resultData: null,
    ratioWidth: 0
  },

  choosePhoto() {
    const that = this
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        that.setData({
          imagePath: res.tempFiles[0].tempFilePath,
          resultData: null
        })
      },
      fail: (err) => {
        console.error('chooseMedia failed:', err)
      }
    })
  },

  async analyzeFood() {
    if (!this.data.imagePath) {
      wx.showToast({ title: '请先选择图片', icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      const result = await api.scanFood(this.data.imagePath)
      if (result.code === 200) {
        const ratioWidth = Math.min(result.data.nutrition.meal_ratio, 150)
        this.setData({
          resultData: result.data,
          ratioWidth
        })
      }
    } catch (err) {
      console.error('Food scan failed:', err)
      wx.showToast({ title: '识别失败，请重试', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  reselectPhoto() {
    this.setData({
      imagePath: '',
      resultData: null,
      loading: false
    })
  }
})
