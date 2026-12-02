<template>
  <view class="page"><text class="title">习惯</text>
    <view class="create"><input v-model="name" maxlength="60" :placeholder="editingId ? '修改习惯名称' : '新增一个习惯'" @confirm="save"/><button class="add" @tap="save">{{ editingId ? '保存修改' : '添加习惯' }}</button><text v-if="editingId" class="cancel" @tap="reset">取消</text></view>
    <view v-if="!habits.length" class="empty">还没有习惯，先添加一项</view>
    <view v-for="habit in habits" :key="habit.id" class="habit"><view class="head"><view @tap="edit(habit)"><text class="name">{{ habit.name }}</text><text class="meta">连续 {{ habit.current_streak }} 天 · 累计 {{ habit.total_checkins }} 次</text></view><button class="checkin" :class="{ checked: habit.checked_in_today }" @tap="toggle(habit)">{{ habit.checked_in_today ? '已打卡' : '打卡' }}</button></view><view class="foot"><text @tap="showRecords(habit)">查看记录</text><text class="delete" @tap="remove(habit)">删除</text></view></view>
    <text v-if="error" class="error">{{ error }}</text>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { listHabits, createHabit, updateHabit, checkIn, cancelCheckIn, deleteHabit, habitRecords } from '../../services/habit.js'
const habits = ref([]); const name = ref(''); const error = ref(''); const editingId = ref(null)
async function load() { try { habits.value = await listHabits(); error.value = '' } catch (e) { error.value = e.message } }
function edit(habit) { editingId.value = habit.id; name.value = habit.name }
function reset() { editingId.value = null; name.value = '' }
async function save() { if (!name.value.trim()) return; try { if (editingId.value) await updateHabit(editingId.value, { name: name.value.trim() }); else await createHabit({ name: name.value.trim() }); reset(); await load() } catch (e) { error.value = e.message } }
async function toggle(habit) { try { if (habit.checked_in_today) await cancelCheckIn(habit.id); else await checkIn(habit.id); await load() } catch (e) { error.value = e.message } }
async function showRecords(habit) { try { const records = await habitRecords(habit.id); const dates = records.slice(0, 10).map(item => item.record_date).join('、') || '暂无记录'; uni.showModal({ title: '最近打卡', content: dates, showCancel: false }) } catch (e) { error.value = e.message } }
function remove(habit) { uni.showModal({ title: '删除习惯', content: `删除“${habit.name}”？历史打卡记录将保留。`, success: async result => { if (result.confirm) { try { await deleteHabit(habit.id); await load() } catch (e) { error.value = e.message } } } }) }
onShow(load)
</script>

<style scoped>
.page{min-height:100vh;padding:38rpx 32rpx 60rpx;background:#f4f6f3;box-sizing:border-box}.title{font-size:38rpx;font-weight:700;color:#193b2b}.create{display:flex;gap:14rpx;align-items:center;margin:28rpx 0;padding:18rpx;background:#fff;border-radius:8rpx}.create input{flex:1;height:70rpx;font-size:26rpx}.add,.checkin{margin:0;background:#236548;color:#fff;font-size:24rpx;border-radius:6rpx}.cancel{font-size:22rpx;color:#65736a}.habit{padding:26rpx 0;border-bottom:1rpx solid #e0e7e1}.head{display:flex;justify-content:space-between;align-items:center}.name,.meta{display:block}.name{font-size:30rpx;font-weight:600;color:#23382c}.meta{margin-top:12rpx;font-size:23rpx;color:#78847c}.checkin{min-width:130rpx}.checked{background:#e0ebe3;color:#236548}.foot{display:flex;gap:30rpx;margin-top:20rpx;font-size:23rpx;color:#317052}.delete{color:#a64e42}.empty,.error{padding:30rpx 0;color:#849087;font-size:26rpx}.error{color:#a64e42}
</style>
