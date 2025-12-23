/**
 * 日期快捷选择工具函数
 */

/**
 * 获取指定月份的最后一天
 * @param {string} monthStr - 月份字符串，格式 'YYYY-MM'
 * @returns {string} 该月最后一天的日期，格式 'YYYY-MM-DD'
 */
export const getLastDayOfMonth = (monthStr) => {
  const [year, month] = monthStr.split('-').map(Number)
  const lastDay = new Date(year, month, 0).getDate()
  return `${year}-${String(month).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`
}

/**
 * 获取时间快捷选项
 */
export const getDateQuickOptions = () => {
  const now = new Date()
  const currentYear = now.getFullYear()
  const currentMonth = now.getMonth() + 1
  
  return [
    { label: '今年', value: 'thisYear' },
    { label: '去年', value: 'lastYear' },
    { label: '本月', value: 'thisMonth' },
    { label: '上月', value: 'lastMonth' },
    { label: '上半年', value: 'firstHalf' },
    { label: '下半年', value: 'secondHalf' },
    { label: '去年上半年', value: 'lastFirstHalf' },
    { label: '去年下半年', value: 'lastSecondHalf' }
  ]
}

/**
 * 根据快捷选项获取日期范围
 * @param {string} option - 快捷选项值
 * @param {boolean} isMonthRange - 是否返回月份范围（用于利润表和现金流量表）
 * @returns {Object} { startDate, endDate } 或 { startMonth, endMonth }
 */
export const getDateRangeByOption = (option, isMonthRange = false) => {
  const now = new Date()
  const currentYear = now.getFullYear()
  const currentMonth = now.getMonth() + 1
  
  let startDate, endDate
  let startMonth, endMonth
  
  switch (option) {
    case 'thisYear':
      // 今年：1月1日 - 今天
      startDate = `${currentYear}-01-01`
      endDate = now.toISOString().split('T')[0]
      startMonth = `${currentYear}-01`
      endMonth = `${currentYear}-${String(currentMonth).padStart(2, '0')}`
      break
      
    case 'lastYear':
      // 去年：去年1月1日 - 去年12月31日
      startDate = `${currentYear - 1}-01-01`
      endDate = `${currentYear - 1}-12-31`
      startMonth = `${currentYear - 1}-01`
      endMonth = `${currentYear - 1}-12`
      break
      
    case 'thisMonth':
      // 本月：本月1日 - 今天
      const thisMonthStart = new Date(currentYear, currentMonth - 1, 1)
      startDate = thisMonthStart.toISOString().split('T')[0]
      endDate = now.toISOString().split('T')[0]
      startMonth = `${currentYear}-${String(currentMonth).padStart(2, '0')}`
      endMonth = `${currentYear}-${String(currentMonth).padStart(2, '0')}`
      break
      
    case 'lastMonth':
      // 上月：上月1日 - 上月最后一天
      const lastMonth = currentMonth === 1 ? 12 : currentMonth - 1
      const lastMonthYear = currentMonth === 1 ? currentYear - 1 : currentYear
      const lastMonthStart = new Date(lastMonthYear, lastMonth - 1, 1)
      const lastMonthEnd = new Date(lastMonthYear, lastMonth, 0)
      startDate = lastMonthStart.toISOString().split('T')[0]
      endDate = lastMonthEnd.toISOString().split('T')[0]
      startMonth = `${lastMonthYear}-${String(lastMonth).padStart(2, '0')}`
      endMonth = `${lastMonthYear}-${String(lastMonth).padStart(2, '0')}`
      break
      
    case 'firstHalf':
      // 上半年：1月1日 - 6月30日
      startDate = `${currentYear}-01-01`
      endDate = `${currentYear}-06-30`
      startMonth = `${currentYear}-01`
      endMonth = `${currentYear}-06`
      break
      
    case 'secondHalf':
      // 下半年：7月1日 - 今天（或12月31日）
      startDate = `${currentYear}-07-01`
      endDate = now.toISOString().split('T')[0]
      startMonth = `${currentYear}-07`
      endMonth = `${currentYear}-${String(currentMonth).padStart(2, '0')}`
      break
      
    case 'lastFirstHalf':
      // 去年上半年：去年1月1日 - 去年6月30日
      startDate = `${currentYear - 1}-01-01`
      endDate = `${currentYear - 1}-06-30`
      startMonth = `${currentYear - 1}-01`
      endMonth = `${currentYear - 1}-06`
      break
      
    case 'lastSecondHalf':
      // 去年下半年：去年7月1日 - 去年12月31日
      startDate = `${currentYear - 1}-07-01`
      endDate = `${currentYear - 1}-12-31`
      startMonth = `${currentYear - 1}-07`
      endMonth = `${currentYear - 1}-12`
      break
      
    default:
      return null
  }
  
  if (isMonthRange) {
    return { startMonth, endMonth }
  }
  
  return { startDate, endDate }
}

