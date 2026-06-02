const api = require('../../utils/api')

Page({
  data: {
    reminder: {
      water_reminder: true,
      water_interval: 60,
      exercise_reminder: true,
      exercise_time: '08:00',
      checkup_reminder: true,
      checkup_date: '01-15'
    }
  },

  onShow() {
    this.loadSettings()
  },

  async loadSettings() {
    try {
      const res = await api.getReminders()
      if (res.data) {
        this.setData({ reminder: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async onSwitch(e) {
    const key = e.currentTarget.dataset.key
    const value = e.detail.value
    const reminder = { ...this.data.reminder, [key]: value }
    this.setData({ reminder })

    try {
      await api.updateReminders({ [key]: value })
    } catch (err) {
      // 回滚
      this.setData({ [`reminder.${key}`]: !value })
    }
  },

  async setInterval(e) {
    const val = parseInt(e.currentTarget.dataset.val)
    this.setData({ 'reminder.water_interval': val })
    try {
      await api.updateReminders({ water_interval: val })
    } catch (err) {
      console.error(err)
    }
  },

  async onTimeChange(e) {
    this.setData({ 'reminder.exercise_time': e.detail.value })
    try {
      await api.updateReminders({ exercise_time: e.detail.value })
    } catch (err) {
      console.error(err)
    }
  },

  async onCheckDateChange(e) {
    const date = e.detail.value.slice(5) // MM-DD
    this.setData({ 'reminder.checkup_date': date })
    try {
      await api.updateReminders({ checkup_date: date })
    } catch (err) {
      console.error(err)
    }
  }
})
