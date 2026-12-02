<template>
  <view class="page"><text class="title">我的</text><view class="account"><text class="name">{{ user?.nickname || (user ? '轻记用户' : '尚未登录') }}</text><text class="meta">{{ user ? '数据已同步至账号' : '登录后同步你的待办、习惯与笔记' }}</text><button v-if="!user" class="action" @tap="signIn">微信登录</button><button v-else class="action secondary" @tap="signOut">退出登录</button></view><navigator class="link" url="/pages/statistics/index">数据统计 <text>›</text></navigator><view class="policy"><text>轻记仅保存完成个人效率管理所需的信息。</text><text>用户协议和隐私保护指引需在提交审核前补齐。</text><text v-if="user" class="delete-account" @tap="confirmDelete">注销账号</text></view><text v-if="error" class="error">{{ error }}</text></view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getUser, clearSession } from '../../services/auth.js'
import { login, deleteAccount } from '../../services/auth-api.js'
const user = ref(null); const error = ref('')
onShow(() => { user.value = getUser() })
async function signIn() { try { user.value = await login(); error.value = '' } catch (e) { error.value = e.message } }
function signOut() { clearSession(); user.value = null }
function confirmDelete() {
  uni.showModal({ title: '注销账号', content: '账号及其待办、习惯、打卡记录和笔记将被永久删除。此操作无法撤销。', success: result => {
    if (!result.confirm) return
    uni.showModal({ title: '再次确认', content: '确认永久注销并删除全部账号数据？', success: async finalResult => {
      if (!finalResult.confirm) return
      try { await deleteAccount(); clearSession(); user.value = null; error.value = '' } catch (e) { error.value = e.message }
    } })
  } })
}
</script>

<style scoped>
.page{min-height:100vh;padding:38rpx 32rpx 60rpx;background:#f4f6f3;box-sizing:border-box}.title{font-size:38rpx;font-weight:700;color:#193b2b}.account{margin-top:28rpx;padding:30rpx;background:#fff;border-radius:8rpx}.name,.meta{display:block}.name{font-size:32rpx;font-weight:650;color:#26382e}.meta{margin-top:12rpx;font-size:24rpx;color:#78847c}.action{margin:28rpx 0 0;background:#236548;color:#fff;font-size:26rpx;border-radius:6rpx}.secondary{background:#e8eeea;color:#355b45}.link{display:flex;justify-content:space-between;margin-top:22rpx;padding:26rpx 4rpx;border-bottom:1rpx solid #e0e7e1;color:#293a30;font-size:27rpx}.link text{color:#819087}.policy{display:flex;flex-direction:column;gap:12rpx;margin-top:30rpx;color:#8a948d;font-size:22rpx}.delete-account{margin-top:24rpx;color:#a64e42}.error{display:block;margin-top:24rpx;color:#a64e42;font-size:24rpx}
</style>
