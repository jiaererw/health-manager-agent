const api = require('../../utils/api')

Page({
  data: {
    height: '',
    weight: '',
    age: '',
    genderIdx: 0,
    genders: ['男', '女'],
    goal: '减肥',
    targetKg: '',
    targetMonths: '3',
    loading: false,
    planData: null,
    weeklyData: null,
    mealList: [],
    synced: false
  },

  onFieldInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
  },

  onGenderChange(e) {
    this.setData({ genderIdx: parseInt(e.detail.value) })
  },

  setGoal(e) {
    this.setData({ goal: e.currentTarget.dataset.goal })
  },

  _getParams() {
    const { height, weight, age, genderIdx, genders, goal, targetKg, targetMonths } = this.data
    if (!height || !weight || !age) {
      wx.showToast({ title: '请填写身高、体重和年龄', icon: 'none' })
      return null
    }
    return {
      height: parseFloat(height),
      weight: parseFloat(weight),
      age: parseInt(age),
      gender: genders[genderIdx],
      goal,
      target_kg: parseFloat(targetKg) || 0,
      target_months: parseInt(targetMonths) || 3
    }
  },

  _buildMealList(plan) {
    return [
      { meal: 'breakfast', label: '早餐 · PETIT DÉJEUNER', items: plan.breakfast.items, calories: plan.breakfast.calories },
      { meal: 'lunch', label: '午餐 · DÉJEUNER', items: plan.lunch.items, calories: plan.lunch.calories },
      { meal: 'dinner', label: '晚餐 · DÎNER', items: plan.dinner.items, calories: plan.dinner.calories },
      { meal: 'snack', label: '加餐 · COLLATION', items: plan.snack.items, calories: plan.snack.calories }
    ]
  },

  async generatePlan() {
    const params = this._getParams()
    if (!params) return

    this.setData({ loading: true, weeklyData: null, synced: false })
    try {
      const res = await api.generateDietPlan(params)
      const planData = res.data
      const mealList = this._buildMealList(planData.today_plan)
      this.setData({ planData, mealList })
      wx.pageScrollTo({ scrollTop: 400, duration: 300 })
    } catch (err) {
      console.error('Generate diet plan failed:', err)
    } finally {
      this.setData({ loading: false })
    }
  },

  async generateWeekly() {
    const params = this._getParams()
    if (!params) return

    this.setData({ loading: true, synced: false })
    try {
      // 先生成今日计划，再生成周菜单
      const planRes = await api.generateDietPlan(params)
      const planData = planRes.data
      const mealList = this._buildMealList(planData.today_plan)
      this.setData({ planData, mealList })

      const weeklyRes = await api.generateWeeklyMenu(params)
      this.setData({ weeklyData: weeklyRes.data })
      wx.pageScrollTo({ scrollTop: 800, duration: 300 })
    } catch (err) {
      console.error('Generate weekly menu failed:', err)
    } finally {
      this.setData({ loading: false })
    }
  },

  async syncToHome() {
    const { planData } = this.data
    if (!planData) {
      wx.showToast({ title: '请先生成饮食计划', icon: 'none' })
      return
    }

    wx.showLoading({ title: '同步中...' })
    try {
      await api.syncMealPlan({
        plan_data: planData,
        params: {
          height: parseFloat(this.data.height),
          weight: parseFloat(this.data.weight),
          age: parseInt(this.data.age),
          gender: this.data.genders[this.data.genderIdx],
          goal: this.data.goal
        },
        carb_day: planData.user_info.carb_day || '',
        plan_type: 'today'
      })
      wx.hideLoading()
      this.setData({ synced: true })
      wx.showToast({ title: '已同步至首页', icon: 'success' })
    } catch (err) {
      wx.hideLoading()
      wx.showToast({ title: '同步失败，请重试', icon: 'none' })
      console.error('Sync meal plan failed:', err)
    }
  }
})
