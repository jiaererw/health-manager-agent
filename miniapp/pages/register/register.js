const api = require('../../utils/api')

Page({
  data: {
    username: '',
    phone: '',
    password: '',
    age: '',
    genders: ['保密', '男', '女'],
    genderIdx: 0,
    loading: false
  },

  onFieldChange(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
  },

  onGenderChange(e) {
    this.setData({ genderIdx: parseInt(e.detail.value) })
  },

  async handleRegister() {
    const { username, phone, password, age, genders, genderIdx } = this.data
    if (!username.trim()) {
      wx.showToast({ title: '请输入用户名', icon: 'none' })
      return
    }
    if (!phone || phone.length !== 11) {
      wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
      return
    }
    if (!password || password.length < 6) {
      wx.showToast({ title: '密码长度至少6位', icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      const res = await api.register({
        username: username.trim(),
        phone,
        password,
        age: parseInt(age) || null,
        gender: genders[genderIdx]
      })
      wx.setStorageSync('token', res.data.token)
      getApp().globalData.token = res.data.token
      getApp().globalData.userInfo = res.data.user
      getApp().globalData.isGuest = false
      wx.showToast({ title: '注册成功', icon: 'success' })
      setTimeout(() => wx.switchTab({ url: '/pages/home/home' }), 800)
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  }
})
