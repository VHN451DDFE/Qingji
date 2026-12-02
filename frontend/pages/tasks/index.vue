<template>
  <view class="page">
    <text class="title">待办</text>
    <view class="filters"><text v-for="item in filters" :key="item.value" :class="{ selected: filter === item.value }" @tap="filter = item.value; load()">{{ item.label }}</text></view>
    <view class="create"><input v-model="title" class="input" maxlength="100" :placeholder="editingId ? '修改任务标题' : '写下要做的事'" @confirm="save" /><picker mode="date" :value="dueDate" @change="dueDate = $event.detail.value"><view class="due-date">{{ dueDate || '设置截止日期' }}</view></picker><view class="priorities"><text v-for="item in priorities" :key="item.value" :class="{ active: priority === item.value }" @tap="priority = item.value">{{ item.label }}</text></view><button class="add" @tap="save">{{ editingId ? '保存修改' : '添加任务' }}</button><text v-if="editingId" class="cancel" @tap="reset">取消编辑</text></view>
    <view v-if="!tasks.length" class="empty">没有符合条件的任务</view>
    <view v-for="task in tasks" :key="task.id" class="task"><view class="task-main"><text class="check" :class="{ checked: task.status === 'completed' }" @tap="toggle(task)">{{ task.status === 'completed' ? '✓' : '' }}</text><view class="task-copy" @tap="edit(task)"><text :class="{ crossed: task.status === 'completed' }">{{ task.title }}</text><text class="meta">{{ priorityText(task.priority) }}<template v-if="task.due_date"> · {{ task.due_date.slice(0, 10) }}</template></text></view><text class="remove" @tap="remove(task)">删除</text></view></view>
    <text v-if="error" class="error">{{ error }}</text>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { listTasks, createTask, updateTask, completeTask, reopenTask, deleteTask } from '../../services/task.js'

const tasks = ref([]); const title = ref(''); const priority = ref('medium'); const filter = ref(''); const dueDate = ref(''); const editingId = ref(null)
const error = ref('')
const filters = [{ label: '全部', value: '' }, { label: '待完成', value: 'pending' }, { label: '已完成', value: 'completed' }]
const priorities = [{ label: '低', value: 'low' }, { label: '中', value: 'medium' }, { label: '高', value: 'high' }]
const priorityText = value => ({ low: '低优先级', medium: '普通', high: '高优先级' }[value])
async function load() { try { tasks.value = await listTasks(filter.value); error.value = '' } catch (e) { error.value = e.message } }
function edit(task) { editingId.value = task.id; title.value = task.title; priority.value = task.priority; dueDate.value = task.due_date ? task.due_date.slice(0, 10) : '' }
function reset() { editingId.value = null; title.value = ''; priority.value = 'medium'; dueDate.value = '' }
async function save() { if (!title.value.trim()) return; try { const values = { title: title.value.trim(), priority: priority.value, due_date: dueDate.value ? `${dueDate.value}T23:59:59+08:00` : null }; if (editingId.value) await updateTask(editingId.value, values); else await createTask(values); reset(); await load() } catch (e) { error.value = e.message } }
async function toggle(task) { try { if (task.status === 'completed') await reopenTask(task.id); else await completeTask(task.id); await load() } catch (e) { error.value = e.message } }
function remove(task) { uni.showModal({ title: '删除任务', content: `确定删除“${task.title}”吗？`, success: async result => { if (result.confirm) { try { await deleteTask(task.id); await load() } catch (e) { error.value = e.message } } } }) }
onShow(load)
</script>

<style scoped>
.page{min-height:100vh;padding:38rpx 32rpx 60rpx;background:#f4f6f3;box-sizing:border-box}.title{font-size:38rpx;font-weight:700;color:#193b2b}.filters,.priorities{display:flex;gap:28rpx;align-items:center}.filters{padding:28rpx 0;color:#748078;font-size:26rpx}.selected{color:#236548;font-weight:650}.create{padding:24rpx;background:#fff;border-radius:8rpx}.input{height:76rpx;font-size:28rpx}.due-date{padding-top:14rpx;color:#5f7166;font-size:24rpx}.priorities{padding:18rpx 0 22rpx;color:#849087;font-size:24rpx}.active{color:#216847;font-weight:700}.add{margin:0;background:#236548;color:#fff;font-size:27rpx;border-radius:6rpx}.cancel{display:block;margin-top:14rpx;text-align:center;color:#68766e;font-size:23rpx}.task{padding:26rpx 4rpx;border-bottom:1rpx solid #e0e7e1}.task-main{display:flex;align-items:center}.check{width:36rpx;height:36rpx;line-height:36rpx;text-align:center;border:2rpx solid #a5b0a8;border-radius:50%;margin-right:20rpx;color:#fff}.checked{background:#2c7654;border-color:#2c7654}.task-copy{flex:1;display:flex;flex-direction:column;gap:10rpx;font-size:28rpx;color:#26382e}.meta{font-size:22rpx;color:#7e8981}.crossed{color:#9aa39d;text-decoration:line-through}.remove{padding:10rpx;color:#a64e42;font-size:23rpx}.empty,.error{display:block;padding:34rpx 0;color:#849087;font-size:26rpx}.error{color:#a64e42}
</style>
