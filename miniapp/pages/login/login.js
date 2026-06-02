const api = require('../../utils/api')

Page({
  data: {
    mode: 'password',
    account: '',
    phone: '',
    password: '',
    code: '',
    codeSending: false,
    countdown: 0,
    loading: false,

    showAgreement: false,
    agreed: false,
    pendingAction: '',
    phoneEncrypted: null,

    showWxConfirm: false,
    wxUserInfo: null
  },

  /* ── Mode switching ── */
  switchMode(e) {
    const mode = e.currentTarget.dataset.mode
    this.setData({ mode })
  },

  /* ── Input bindings ── */
  onAccountInput(e) { this.setData({ account: e.detail.value }) },
  onPhoneInput(e) { this.setData({ phone: e.detail.value }) },
  onPwdInput(e) { this.setData({ password: e.detail.value }) },
  onCodeInput(e) { this.setData({ code: e.detail.value }) },

  /* ── Password login ── */
  async handleLogin() {
    const { account, password } = this.data
    if (!account || !account.trim()) {
      wx.showToast({ title: '请输入用户名或手机号', icon: 'none' })
      return
    }
    if (!password || password.length < 6) {
      wx.showToast({ title: '密码长度至少6位', icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      const res = await api.login({ account: account.trim(), password })
      this._onLoginSuccess(res)
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  },

  /* ── SMS login ── */
  sendSmsCode() {
    const { phone, countdown } = this.data
    if (countdown > 0) return
    if (!phone || phone.length !== 11) {
      wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
      return
    }

    this.setData({ codeSending: true })
    api.sendSmsCode(phone).then(() => {
      wx.showToast({ title: '验证码已发送', icon: 'success' })
      this._startCountdown()
    }).catch((err) => {
      console.error('[sendSmsCode] failed:', err)
    }).finally(() => {
      this.setData({ codeSending: false })
    })
  },

  _startCountdown() {
    this.setData({ countdown: 60 })
    const timer = setInterval(() => {
      const next = this.data.countdown - 1
      if (next <= 0) {
        clearInterval(timer)
        this.setData({ countdown: 0 })
      } else {
        this.setData({ countdown: next })
      }
    }, 1000)
  },

  handleSmsLogin() {
    const { phone, code } = this.data
    if (!phone || phone.length !== 11) {
      wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
      return
    }
    if (!code || code.length < 4) {
      wx.showToast({ title: '请输入验证码', icon: 'none' })
      return
    }

    if (!wx.getStorageSync('agreementAccepted')) {
      this.setData({ showAgreement: true, pendingAction: 'sms' })
      return
    }
    this._doSmsLogin()
  },

  async _doSmsLogin() {
    this.setData({ loading: true })
    try {
      const res = await api.smsLogin(this.data.phone, this.data.code)
      this._onLoginSuccess(res)
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  },

  /* ── WeChat login ── */
  handleWechatLogin() {
    if (!wx.getStorageSync('agreementAccepted')) {
      this.setData({ showAgreement: true, pendingAction: 'wechat' })
      return
    }
    this._showWxConfirm()
  },

  _showWxConfirm() {
    this.setData({ showWxConfirm: true })
  },

  cancelWechatLogin() {
    this.setData({ showWxConfirm: false, wxUserInfo: null })
  },

  confirmWechatLogin() {
    const that = this
    wx.getUserProfile({
      desc: '用于微信登录',
      success: (profileRes) => {
        const userInfo = profileRes.userInfo
        that.setData({ wxUserInfo: userInfo })
        wx.login({
          success: (loginRes) => {
            if (loginRes.code) {
              that._doWechatLogin(loginRes.code, userInfo)
            } else {
              wx.showToast({ title: '微信登录失败', icon: 'none' })
            }
          },
          fail: () => {
            wx.showToast({ title: '微信登录失败', icon: 'none' })
          }
        })
      },
      fail: (err) => {
        console.error(err)
        if (err.errMsg && err.errMsg.includes('cancel')) {
          // user cancelled, do nothing
        } else {
          wx.showToast({ title: '获取微信信息失败', icon: 'none' })
        }
      }
    })
  },

  async _doWechatLogin(code, userInfo) {
    this.setData({ loading: true, showWxConfirm: false })
    try {
      const res = await api.wechatLogin(code, userInfo)
      this._onLoginSuccess(res)
    } catch (err) {
      console.error(err)
      wx.showToast({ title: '微信登录失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  /* ── Phone one-click login (WeChat getPhoneNumber) ── */
  handleGetPhoneNumber(e) {
    if (e.detail.errMsg !== 'getPhoneNumber:ok') {
      return
    }
    if (!wx.getStorageSync('agreementAccepted')) {
      this.setData({ showAgreement: true, pendingAction: 'phone', phoneEncrypted: e.detail })
      return
    }
    this._doPhoneLogin(e.detail)
  },

  async _doPhoneLogin(phoneData) {
    this.setData({ loading: true })
    try {
      const res = await api.phoneLogin(phoneData.encryptedData, phoneData.iv)
      this._onLoginSuccess(res)
    } catch (err) {
      console.error('[phoneLogin] failed:', err)
    } finally {
      this.setData({ loading: false })
    }
  },

  /* ── Agreement popup ── */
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
    this.setData({ showAgreement: false, agreed: false })

    const action = this.data.pendingAction
    this.setData({ pendingAction: '' })
    if (action === 'sms') {
      this._doSmsLogin()
    } else if (action === 'wechat') {
      this._showWxConfirm()
    } else if (action === 'phone') {
      this._doPhoneLogin(this.data.phoneEncrypted)
    }
  },

  /* ── Shared login success ── */
  _onLoginSuccess(res) {
    wx.setStorageSync('token', res.data.token)
    const app = getApp()
    app.globalData.token = res.data.token
    app.globalData.userInfo = res.data.user
    app.globalData.isGuest = false
    wx.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => wx.switchTab({ url: '/pages/home/home' }), 800)
  },

  /* ── Navigation ── */
  goRegister() {
    wx.navigateTo({ url: '/pages/register/register' })
  },

  noop() {}
})
