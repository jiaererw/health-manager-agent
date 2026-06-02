Page({
  onLoad() {
    console.log('[splash] onLoad fired')
    setTimeout(() => {
      const token = wx.getStorageSync('token')
      console.log('[splash] token:', token ? 'found' : 'not found')
      if (token) {
        console.log('[splash] switching to home')
        wx.switchTab({ url: '/pages/home/home' })
      } else {
        console.log('[splash] redirecting to intro')
        wx.redirectTo({ url: '/pages/intro/intro' })
      }
    }, 2000)
  }
})
