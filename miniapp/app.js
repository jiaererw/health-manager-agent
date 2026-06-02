App({
  globalData: {
    // 真机调试时改为电脑局域网 IP，模拟器自动用 127.0.0.1
    lanIp: '172.20.10.4',
    baseUrl: '',
    token: '',
    userInfo: null,
    isGuest: false,
    agreementAccepted: false
  },

  onLaunch() {
    const sys = wx.getSystemInfoSync()
    const isDevtools = sys.platform === 'devtools'
    this.globalData.baseUrl = isDevtools
      ? 'http://127.0.0.1:5000'
      : `http://${this.globalData.lanIp}:5000`

    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
      this.checkLogin()
    }
  },

  checkLogin() {
    wx.request({
      url: `${this.globalData.baseUrl}/api/user/profile`,
      header: { 'Authorization': `Bearer ${this.globalData.token}` },
      success: (res) => {
        if (res.data.code === 200) {
          this.globalData.userInfo = res.data.data
        } else {
          this.clearAuth()
        }
      },
      fail: () => {
        this.clearAuth()
      }
    })
  },

  clearAuth() {
    this.globalData.token = ''
    this.globalData.userInfo = null
    wx.removeStorageSync('token')
  }
})
