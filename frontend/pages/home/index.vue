<template>
  <view class="page">
    <view class="heading"><text class="eyebrow">{{ today }}</text><text class="title">今天，轻一点</text></view>
    <view class="summary"><view><text class="number">{{ pendingCount }}</text><text class="caption">待办任务</text></view><view><text class="number">{{ checkedCount }}/{{ habits.length }}</text><text class="caption">习惯打卡</text></view></view>
    <view class="section-head"><text class="section-title">今日待办</text><navigator url="/pages/tasks/index">查看全部</navigator></view>
    <view v-if="!tasks.length" class="empty">今天还没有任务</view>
    <view v-for="task in tasks.slice(0, 5)" :key="task.id" class="row"><text class="dot" :class="{ done: task.status === 'completed' }">{{ task.status === 'completed' ? '✓' : '' }}</text><text class="row-title" :class="{ muted: task.status === 'completed' }">{{ task.title }}</text></view>
    <view v-if="error" class="notice">{{ error }}</view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { listTasks } from '../../services/task.js'
import { listHabits } from '../../services/habit.js'

const tasks = ref([])
const habits = ref([])
const error = ref('')
const pendingCount = computed(() => tasks.value.filter(item => item.status === 'pending').length)
const checkedCount = computed(() => habits.value.filter(item => item.checked_in_today).length)
const now = new Date()
const todayKey = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
const today = new Intl.DateTimeFormat('zh-CN', { month: 'long', day: 'numeric', weekday: 'long' }).format(now)

onShow(async () => {
  try {
    const result = await Promise.all([listTasks(undefined, todayKey), listHabits()])
    tasks.value = result[0]
    habits.value = result[1]
    error.value = ''
  } catch (reason) {
    error.value = reason.message
  }
})
</script>

<style scoped>
.page{min-height:100vh;padding:44rpx 36rpx 60rpx;box-sizing:border-box;background:#f4f6f3}.heading{margin-bottom:34rpx}.eyebrow,.caption{display:block;color:#69766e;font-size:24rpx}.title{display:block;margin-top:14rpx;font-size:42rpx;font-weight:700;color:#183a2b}.summary{display:flex;gap:24rpx;margin-bottom:48rpx}.summary>view{flex:1;padding:28rpx;background:#fff;border-radius:8rpx}.number{display:block;font-size:38rpx;font-weight:700;color:#236548}.caption{margin-top:8rpx}.section-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:20rpx;color:#317052;font-size:25rpx}.section-title{font-size:30rpx;font-weight:650;color:#20382c}.row{display:flex;align-items:center;min-height:86rpx;border-bottom:1rpx solid #e2e8e3}.dot{width:34rpx;height:34rpx;line-height:34rpx;text-align:center;border:2rpx solid #93a198;border-radius:50%;margin-right:20rpx;color:white;font-size:22rpx}.dot.done{background:#2a7654;border-color:#2a7654}.row-title{font-size:28rpx;color:#26362d}.muted{color:#98a19b;text-decoration:line-through}.empty,.notice{padding:30rpx 0;color:#78837c;font-size:26rpx}.notice{color:#9a5a32}
</style>
