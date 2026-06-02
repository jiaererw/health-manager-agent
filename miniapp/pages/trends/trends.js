const api = require('../../utils/api')

Page({
  data: {
    activeTab: 'bmi',
    days: 30,
    chartTitle: 'BMI趋势图',
    bmiData: [],
    bpData: [],
    hrData: [],
    currentData: [],
    hasData: false
  },

  onShow() {
    this.loadTrends()
  },

  async loadTrends() {
    try {
      const res = await api.getTrends(this.data.days)
      const data = res.data
      this.setData({
        bmiData: data.bmi || [],
        bpData: data.blood_pressure || [],
        hrData: data.heart_rate || []
      })
      this.updateCurrentData()
      this.drawChart()
    } catch (err) {
      console.error(err)
    }
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    const titles = { bmi: 'BMI趋势图', bp: '血压趋势图', hr: '心率趋势图' }
    this.setData({ activeTab: tab, chartTitle: titles[tab] })
    this.updateCurrentData()
    this.drawChart()
  },

  updateCurrentData() {
    const tab = this.data.activeTab
    let currentData = []
    if (tab === 'bmi') currentData = this.data.bmiData
    else if (tab === 'bp') currentData = this.data.bpData
    else currentData = this.data.hrData

    this.setData({ currentData, hasData: currentData.length > 0 })
  },

  drawChart() {
    const currentData = this.data.currentData
    if (currentData.length === 0) return

    const query = wx.createSelectorQuery()
    query.select('#trendChart').fields({ node: true, size: true }).exec((res) => {
      if (!res || !res[0]) return
      const canvas = res[0].node
      const ctx = canvas.getContext('2d')
      const dpr = wx.getSystemInfoSync().pixelRatio
      canvas.width = res[0].width * dpr
      canvas.height = res[0].height * dpr
      ctx.scale(dpr, dpr)

      const w = res[0].width
      const h = res[0].height
      const pad = { top: 20, right: 20, bottom: 40, left: 50 }
      const chartW = w - pad.left - pad.right
      const chartH = h - pad.top - pad.bottom

      ctx.clearRect(0, 0, w, h)

      // 取最大值最小值
      const values = currentData.map(d => {
        if (this.data.activeTab === 'bp') return Math.max(d.systolic || 0, d.diastolic || 0)
        return d.value || 0
      })
      const maxVal = Math.max(...values) * 1.1 || 100
      const minVal = Math.min(...values) * 0.9 || 0
      const range = maxVal - minVal || 1

      // 画网格
      ctx.strokeStyle = 'rgba(0,0,0,0.04)'
      ctx.lineWidth = 0.5
      for (let i = 0; i <= 4; i++) {
        const y = pad.top + (chartH / 4) * i
        ctx.beginPath()
        ctx.moveTo(pad.left, y)
        ctx.lineTo(w - pad.right, y)
        ctx.stroke()

        // Y轴标签
        const label = Math.round(maxVal - (range / 4) * i)
        ctx.fillStyle = 'rgba(0,0,0,0.25)'
        ctx.font = '11px sans-serif'
        ctx.textAlign = 'right'
        ctx.fillText(label, pad.left - 6, y + 4)
      }

      // 画X轴日期
      ctx.fillStyle = 'rgba(0,0,0,0.25)'
      ctx.font = '10px sans-serif'
      ctx.textAlign = 'center'
      const step = Math.max(1, Math.floor(currentData.length / 5))
      currentData.forEach((d, i) => {
        if (i % step === 0 || i === currentData.length - 1) {
          const x = pad.left + (chartW / Math.max(1, currentData.length - 1)) * i
          ctx.fillText(d.date.slice(5), x, h - 6)
        }
      })

      // 画线
      const drawLine = (dataKey, color) => {
        ctx.strokeStyle = color
        ctx.lineWidth = 2
        ctx.beginPath()
        currentData.forEach((d, i) => {
          const x = pad.left + (chartW / Math.max(1, currentData.length - 1)) * i
          const val = dataKey ? (d[dataKey] || 0) : (d.value || 0)
          const y = pad.top + chartH - ((val - minVal) / range) * chartH
          if (i === 0) ctx.moveTo(x, y)
          else ctx.lineTo(x, y)
        })
        ctx.stroke()

        // 画点
        currentData.forEach((d, i) => {
          const x = pad.left + (chartW / Math.max(1, currentData.length - 1)) * i
          const val = dataKey ? (d[dataKey] || 0) : (d.value || 0)
          const y = pad.top + chartH - ((val - minVal) / range) * chartH
          ctx.fillStyle = color
          ctx.beginPath()
          ctx.arc(x, y, 3, 0, Math.PI * 2)
          ctx.fill()
        })
      }

      if (this.data.activeTab === 'bp') {
        drawLine('systolic', '#AD645E')
        drawLine('diastolic', '#5A7688')
        // 图例
        ctx.font = '10px sans-serif'
        ctx.textAlign = 'left'
        ctx.fillStyle = '#AD645E'
        ctx.fillText('收缩压', pad.left, 14)
        ctx.fillStyle = '#5A7688'
        ctx.fillText('舒张压', pad.left + 80, 14)
      } else if (this.data.activeTab === 'hr') {
        drawLine(null, '#847566')
      } else {
        drawLine(null, '#5A885A')
      }
    })
  }
})
