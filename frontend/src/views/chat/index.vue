<template>
  <div class="chat-page flex h-full">
    <!-- 对话列表 -->
    <div class="chat-sidebar w-260px border-r border-gray-200 bg-white p-4">
      <el-button type="primary" class="w-full mb-4" @click="startNewChat">
        <el-icon><Plus /></el-icon>
        新建对话
      </el-button>
      <el-input
        v-model="searchKeyword"
        placeholder="搜索对话..."
        :prefix-icon="Search"
        size="small"
        class="mb-4"
      />
      <div class="conversation-list">
        <div
          v-for="conv in conversations"
          :key="conv.id"
          class="conversation-item p-3 mb-2 rounded cursor-pointer"
          :class="{ active: conv.id === currentConvId }"
          @click="selectConversation(conv.id)"
        >
          <div class="text-sm text-ellipsis">{{ conv.title }}</div>
          <div class="text-xs text-gray-400 mt-1">{{ conv.updatedAt }}</div>
        </div>
      </div>
    </div>

    <!-- 对话主区域 -->
    <div class="chat-main flex-1 flex flex-col">
      <!-- 消息列表 -->
      <div ref="messageContainer" class="message-list flex-1 overflow-y-auto p-6">
        <div
          v-for="msg in messages"
          :key="msg.id"
          class="message-item mb-6"
          :class="msg.role === 'user' ? 'flex-row-reverse' : ''"
        >
          <div class="flex" :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">
            <el-avatar v-if="msg.role === 'assistant'" :size="36" icon="ChatDotRound" />
            <div
              class="message-bubble mx-3 p-3 rounded-lg max-w-70%"
              :class="msg.role === 'user' ? 'bg-blue-500 text-white' : 'bg-white'"
            >
              <div v-html="msg.content" />
              <div v-if="msg.references" class="references mt-2 pt-2 border-t text-xs text-gray-400">
                <span v-for="ref in msg.references" :key="ref.id" class="mr-3">
                  [{{ ref.source }}]
                </span>
              </div>
            </div>
            <el-avatar v-if="msg.role === 'user'" :size="36" icon="UserFilled" />
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input border-t border-gray-200 bg-white p-4">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="3"
          placeholder="请输入您的问题... (Enter 发送, Shift+Enter 换行)"
          @keydown.enter.exact.prevent="sendMessage"
        />
        <div class="flex-between mt-3">
          <div class="flex gap-2">
            <el-select v-model="selectedKB" placeholder="选择知识库" size="small" class="w-200px">
              <el-option label="全部知识库" value="all" />
            </el-select>
          </div>
          <el-button type="primary" :disabled="!inputText.trim()" @click="sendMessage">
            发送
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { Search } from '@element-plus/icons-vue'

const conversations = ref<any[]>([])
const messages = ref<any[]>([])
const currentConvId = ref<number | null>(null)
const inputText = ref('')
const searchKeyword = ref('')
const selectedKB = ref('all')
const messageContainer = ref<HTMLElement>()

function startNewChat() {}
function selectConversation(id: number) {}
function sendMessage() {}
</script>

<style scoped>
.conversation-item:hover { background: #f5f7fa; }
.conversation-item.active { background: #ecf5ff; border-left: 3px solid #409eff; }
.message-bubble { box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
</style>
