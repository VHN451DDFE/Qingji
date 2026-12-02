<template>
  <view class="page"><text class="title">笔记</text>
    <input v-model="search" class="search" placeholder="搜索标题和内容" confirm-type="search" @confirm="load" />
    <view class="editor"><input v-model="title" maxlength="100" placeholder="笔记标题"/><textarea v-model="content" maxlength="10000" placeholder="记录想法"/><button class="save" @tap="save">{{ editingId ? '保存修改' : '新建笔记' }}</button><text v-if="editingId" class="cancel" @tap="reset">取消编辑</text></view>
    <view v-if="!notes.length" class="empty">没有笔记</view>
    <view v-for="note in notes" :key="note.id" class="note"><view class="note-body" @tap="edit(note)"><text class="note-title">{{ note.title }}</text><text class="preview">{{ note.content || '空笔记' }}</text><text class="meta">{{ note.updated_at.slice(0, 10) }}</text></view><text class="delete" @tap="remove(note)">删除</text></view>
    <text v-if="error" class="error">{{ error }}</text>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { listNotes, createNote, updateNote, deleteNote } from '../../services/note.js'
const notes = ref([]); const search = ref(''); const title = ref(''); const content = ref(''); const editingId = ref(null); const error = ref('')
async function load() { try { notes.value = await listNotes(search.value.trim()); error.value = '' } catch (e) { error.value = e.message } }
function reset() { editingId.value = null; title.value = ''; content.value = '' }
function edit(note) { editingId.value = note.id; title.value = note.title; content.value = note.content }
async function save() { if (!title.value.trim()) { error.value = '标题不能为空'; return } try { const payload = { title: title.value.trim(), content: content.value }; if (editingId.value) await updateNote(editingId.value, payload); else await createNote(payload); reset(); await load() } catch (e) { error.value = e.message } }
function remove(note) { uni.showModal({ title: '删除笔记', content: `确定删除“${note.title}”吗？`, success: async result => { if (result.confirm) { try { await deleteNote(note.id); if (editingId.value === note.id) reset(); await load() } catch (e) { error.value = e.message } } } }) }
onShow(load)
</script>

<style scoped>
.page{min-height:100vh;padding:38rpx 32rpx 60rpx;background:#f4f6f3;box-sizing:border-box}.title{font-size:38rpx;font-weight:700;color:#193b2b}.search,.editor{margin-top:24rpx;padding:20rpx;background:#fff;border-radius:8rpx}.search{height:68rpx;font-size:26rpx}.editor input{height:68rpx;font-size:27rpx;border-bottom:1rpx solid #e2e8e3}.editor textarea{width:100%;height:160rpx;padding-top:20rpx;font-size:25rpx;box-sizing:border-box}.save{margin:12rpx 0 0;background:#236548;color:white;font-size:26rpx;border-radius:6rpx}.cancel{display:block;margin-top:16rpx;text-align:center;color:#68766e;font-size:23rpx}.note{display:flex;align-items:center;padding:24rpx 4rpx;border-bottom:1rpx solid #e0e7e1}.note-body{flex:1;min-width:0}.note-title,.preview,.meta{display:block}.note-title{font-size:28rpx;font-weight:600;color:#293a30}.preview{margin-top:8rpx;color:#78847c;font-size:24rpx;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.meta{margin-top:10rpx;color:#98a29b;font-size:21rpx}.delete{padding:12rpx;color:#a64e42;font-size:23rpx}.empty,.error{padding:26rpx 0;color:#849087;font-size:25rpx}.error{color:#a64e42}
</style>
