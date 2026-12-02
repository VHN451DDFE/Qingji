<template>
  <view class="page"><text class="title">数据统计</text><view v-if="data" class="metrics"><view><text>{{ data.total_tasks }}</text><label>总任务</label></view><view><text>{{ data.completed_tasks }}</text><label>已完成</label></view><view><text>{{ data.task_completion_rate }}%</text><label>完成率</label></view><view><text>{{ data.total_checkins }}</text><label>累计打卡</label></view><view><text>{{ data.current_streak }}</text><label>当前连续天数</label></view></view>
    <view v-if="data" class="trend"><text class="heading">近七日完成任务</text><view v-for="item in data.task_completions_last_7_days" :key="item.date" class="bar-row"><text>{{ item.date.slice(5) }}</text><view class="track"><view class="bar" :style="{ width: barWidth(item.count, maxTasks) }"></view></view><text>{{ item.count }}</text></view><text class="heading second">近七日习惯打卡</text><view v-for="item in data.habit_checkins_last_7_days" :key="item.date" class="bar-row"><text>{{ item.date.slice(5) }}</text><view class="track"><view class="bar habit-bar" :style="{ width: barWidth(item.count, maxHabits) }"></view></view><text>{{ item.count }}</text></view></view>
    <text v-if="error" class="error">{{ error }}</text>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { overview } from '../../services/statistics.js'
const data = ref(null); const error = ref('')
const maxTasks = computed(() => Math.max(1, ...(data.value?.task_completions_last_7_days || []).map(item => item.count)))
const maxHabits = computed(() => Math.max(1, ...(data.value?.habit_checkins_last_7_days || []).map(item => item.count)))
const barWidth = (count, max) => `${Math.max(count ? 6 : 0, count / max * 100)}%`
onShow(async () => { try { data.value = await overview(); error.value = '' } catch (e) { error.value = e.message } })
</script>

<style scoped>
.page{min-height:100vh;padding:38rpx 32rpx 60rpx;background:#f4f6f3;box-sizing:border-box}.title{font-size:38rpx;font-weight:700;color:#193b2b}.metrics{display:grid;grid-template-columns:1fr 1fr;gap:14rpx;margin-top:28rpx}.metrics view{padding:24rpx;background:#fff;border-radius:8rpx}.metrics text,.metrics label{display:block}.metrics text{font-size:34rpx;font-weight:700;color:#236548}.metrics label{margin-top:8rpx;color:#78847c;font-size:23rpx}.trend{margin-top:30rpx;padding:26rpx 20rpx;background:#fff;border-radius:8rpx}.heading{display:block;margin-bottom:20rpx;font-size:27rpx;font-weight:650;color:#293a30}.second{margin-top:36rpx}.bar-row{display:grid;grid-template-columns:86rpx 1fr 34rpx;align-items:center;gap:14rpx;height:42rpx;color:#78847c;font-size:21rpx}.track{height:12rpx;background:#edf1ed;border-radius:6rpx;overflow:hidden}.bar{height:100%;background:#367d5c;border-radius:6rpx}.habit-bar{background:#cb7852}.error{display:block;margin-top:28rpx;color:#a64e42;font-size:25rpx}
</style>
