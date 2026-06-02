Page({
  data: {
    showAgreement: true,
    agreed: false
  },

  onLoad() {
    const stored = wx.getStorageSync('agreementAccepted')
    console.log('[intro] onLoad, stored agreement:', stored)
    if (stored) {
      this.setData({ showAgreement: false })
    }
    console.log('[intro] showAgreement:', this.data.showAgreement)
  },

  toggleAgree() {
    this.setData({ agreed: !this.data.agreed })
  },

  acceptAgreement() {
    if (!this.data.agreed) {
      wx.showToast({ title: '请先勾选同意', icon: 'none' })
      return
    }
    wx.setStorageSync('agreementAccepted', true)
    getApp().globalData.agreementAccepted = true
    this.setData({ showAgreement: false })
  },

  goLogin() {
    if (this.data.showAgreement) {
      wx.showToast({ title: '请先同意用户协议', icon: 'none' })
      return
    }
    wx.navigateTo({ url: '/pages/login/login' })
  },

  goRegister() {
    if (this.data.showAgreement) {
      wx.showToast({ title: '请先同意用户协议', icon: 'none' })
      return
    }
    wx.navigateTo({ url: '/pages/register/register' })
  },

  goGuest() {
    getApp().globalData.isGuest = true
    wx.switchTab({ url: '/pages/home/home' })
  },

  noop() {}
})
