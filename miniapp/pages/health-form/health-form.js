const api = require('../../utils/api')

Page({
  data: {
    height: '',
    weight: '',
    bmi: '',
    bmiStatus: '',
    bmiLevel: '',
    systolic_bp: '',
    diastolic_bp: '',
    blood_sugar: '',
    heart_rate: '',
    medical_history: '',
    record_date: '',
    loading: false
  },

  onLoad() {
    const today = new Date()
    this.setData({ record_date: `${today.getFullYear()}-${String(today.getMonth()+1).padStart(2,'0')}-${String(today.getDate()).padStart(2,'0')}` })
  },

  onFieldChange(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
    if (field === 'height' || field === 'weight') {
      this.calcBMI()
    }
  },

  onDateChange(e) {
    this.setData({ record_date: e.detail.value })
  },

  calcBMI() {
    const { height, weight } = this.data
    const h = parseFloat(height)
    const w = parseFloat(weight)
    if (h > 0 && w > 0) {
      const bmi = (w / ((h / 100) ** 2)).toFixed(1)
      let status = '', level = ''
      if (bmi < 18.5) { status = '偏瘦'; level = 'risk' }
      else if (bmi < 24) { status = '正常'; level = 'health' }
      else if (bmi < 28) { status = '偏重'; level = 'risk' }
      else { status = '肥胖'; level = 'danger' }
      this.setData({ bmi, bmiStatus: status, bmiLevel: level })
    }
  },

  async handleSubmit() {
    const { height, weight, systolic_bp, diastolic_bp, blood_sugar, heart_rate, medical_history, record_date } = this.data
    if (!height || !weight) {
      wx.showToast({ title: '请填写身高和体重', icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      await api.addHealthRecord({
        height: parseFloat(height),
        weight: parseFloat(weight),
        systolic_bp: parseInt(systolic_bp) || null,
        diastolic_bp: parseInt(diastolic_bp) || null,
        blood_sugar: parseFloat(blood_sugar) || null,
        heart_rate: parseInt(heart_rate) || null,
        medical_history: medical_history || '',
        record_date: record_date
      })
      wx.showToast({ title: '保存成功', icon: 'success' })
      setTimeout(() => wx.navigateBack(), 1000)
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  }
})
