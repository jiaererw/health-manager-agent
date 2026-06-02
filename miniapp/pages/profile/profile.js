const api = require('../../utils/api')

Page({
  data: {
    user: {},
    initial: 'U',
    appBaseUrl: getApp().globalData.baseUrl,
    isGuest: false,
    showEdit: false,
    editForm: { username: '', age: '', genderIdx: 0 },
    genders: ['保密', '男', '女'],
    showAlbumPermission: false,
    albumAgreed: false,
    showAvatarZoom: false,
    avatarVersion: 0
  },

  onShow() {
    this.setData({ isGuest: getApp().globalData.isGuest })
    if (!this.data.isGuest) {
      this.loadProfile()
    }
  },

  async loadProfile() {
    try {
      const res = await api.getProfile()
      const user = res.data
      getApp().globalData.userInfo = user
      this.setData({
        user,
        initial: (user.username || 'U').charAt(0).toUpperCase(),
        avatarVersion: this.data.avatarVersion + 1
      })
    } catch (err) {
      console.error(err)
    }
  },

  onAvatarTap() {
    if (this.data.isGuest) {
      this.guestToast()
      return
    }
    if (!this.data.user.avatar) {
      this.onChooseAvatar()
      return
    }
    this.setData({ showAvatarZoom: !this.data.showAvatarZoom })
  },

  closeAvatarZoom() {
    this.setData({ showAvatarZoom: false })
  },

  onChooseAvatar() {
    if (wx.getStorageSync('albumPermissionAccepted')) {
      this._doChooseAvatar()
    } else {
      this.setData({ showAlbumPermission: true, albumAgreed: false })
    }
  },

  _doChooseAvatar() {
    const that = this
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: async (res) => {
        const tempPath = res.tempFiles[0].tempFilePath
        wx.showLoading({ title: '上传中...' })
        try {
          const result = await api.uploadAvatar(tempPath)
          wx.hideLoading()
          if (result.code === 200) {
            const newAvatar = result.data.avatar
            that.setData({
              'user.avatar': newAvatar,
              avatarVersion: that.data.avatarVersion + 1
            })
            getApp().globalData.userInfo = { ...getApp().globalData.userInfo, avatar: newAvatar }
            wx.showToast({ title: '头像更新成功', icon: 'success' })
            try {
              const profileRes = await api.getProfile()
              const u = profileRes.data
              getApp().globalData.userInfo = u
              that.setData({ user: u, avatarVersion: that.data.avatarVersion + 1 })
            } catch (e) {
            }
          }
        } catch (err) {
          wx.hideLoading()
          wx.showToast({ title: '上传失败，请重试', icon: 'none' })
          console.error('Avatar upload failed:', err)
        }
      },
      fail: (err) => {
        console.error('chooseMedia failed:', err)
      }
    })
  },

  toggleAlbumAgree() {
    this.setData({ albumAgreed: !this.data.albumAgreed })
  },

  acceptAlbumPermission() {
    if (!this.data.albumAgreed) {
      wx.showToast({ title: '请先勾选同意', icon: 'none' })
      return
    }
    wx.setStorageSync('albumPermissionAccepted', true)
    this.setData({ showAlbumPermission: false, albumAgreed: false })
    this._doChooseAvatar()
  },

  cancelAlbumPermission() {
    this.setData({ showAlbumPermission: false, albumAgreed: false })
  },

  showEditModal() {
    const { user } = this.data
    this.setData({
      showEdit: true,
      editForm: {
        username: user.username || '',
        age: String(user.age || ''),
        genderIdx: user.gender === '男' ? 1 : user.gender === '女' ? 2 : 0
      }
    })
  },

  hideEditModal() { this.setData({ showEdit: false }) },

  onEditField(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [`editForm.${field}`]: e.detail.value })
  },

  onEditGender(e) {
    this.setData({ 'editForm.genderIdx': parseInt(e.detail.value) })
  },

  async saveProfile() {
    const { editForm, genders } = this.data
    try {
      await api.updateProfile({
        username: editForm.username,
        age: parseInt(editForm.age) || null,
        gender: genders[editForm.genderIdx]
      })
      wx.showToast({ title: '保存成功', icon: 'success' })
      this.hideEditModal()
      this.loadProfile()
    } catch (err) {
      console.error(err)
    }
  },

  handleLogout() {
    wx.showModal({
      title: '退出登录',
      content: '确认退出当前账户？',
      success: (res) => {
        if (res.confirm) {
          getApp().clearAuth()
          wx.reLaunch({ url: '/pages/intro/intro' })
        }
      }
    })
  },

  goReminder() { wx.navigateTo({ url: '/pages/reminder/reminder' }) },
  goReport() { wx.navigateTo({ url: '/pages/report/report' }) },

  noop() {},

  guestToast() {
    wx.showToast({ title: '请先登录', icon: 'none' })
  },

  goLogin() {
    wx.navigateTo({ url: '/pages/login/login' })
  },

  goRegister() {
    wx.navigateTo({ url: '/pages/register/register' })
  }
})
