<template>
  <div class="flex h-full">
    <div class="w-260px border-r bg-white flex flex-col">
      <div class="p-4">
        <el-button type="primary" class="w-full mb-3" @click="newChat"><el-icon><Plus /></el-icon>新建对话</el-button>
        <el-input v-model="convSearch" placeholder="搜索对话..." :prefix-icon="Search" size="small" clearable @input="loadConvs" />
      </div>
      <div class="flex-1 overflow-y-auto px-2">
        <div v-for="c in convs" :key="c.id" class="p-3 mb-1 rounded cursor-pointer hover:bg-gray-100"
             :class="{ 'bg-blue-50': c.id === curId }" @click="selectConv(c.id)">
          <div class="text-sm font-medium truncate">{{ c.title }}</div>
          <div class="text-xs text-gray-400 mt-1">{{ c.message_count }} 条 · {{ c.updated_at?.slice(0, 10) }}</div>
        </div>
      </div>
    </div>
    <div class="flex-1 flex flex-col bg-gray-50">
      <div ref="msgBox" class="flex-1 overflow-y-auto p-6">
        <el-empty v-if="!curId" description="新建对话开始提问" :image-size="100" class="mt-20" />
        <div v-for="m in msgs" :key="m.id" class="mb-6">
          <div v-if="m.role === 'user'" class="flex justify-end">
            <div class="bg-blue-500 text-white px-4 py-2 rounded-xl max-w-70%">{{ m.content }}</div>
            <el-avatar :size="32" :icon="UserFilled" class="ml-3" />
          </div>
          <div v-else class="flex justify-start">
            <el-avatar :size="32" :icon="ChatDotRound" class="mr-3 flex-shrink-0" />
            <div class="max-w-80%">
              <div class="bg-white px-4 py-2 rounded-xl shadow-sm">
                <div v-if="m.content" class="markdown-body" v-html="md.render(m.content)" />
                <span v-if="m.streaming" class="typing">|</span>
              </div>
              <div v-if="m.refs?.length" class="mt-2 p-2 bg-white rounded border text-xs">
                <div class="font-bold text-gray-500 mb-1">引用来源</div>
                <div v-for="r in m.refs.slice(0,3)" :key="r.id" class="text-gray-500">
                  <el-tag size="small" class="mr-1">{{ (r.score * 100).toFixed(0) }}%</el-tag>
                  {{ r.doc || '未知文档' }}
                </div>
              </div>
              <div v-if="m.role === 'assistant' && !m.streaming" class="flex gap-1 mt-1 ml-1">
                <el-button size="small" text :type="m.feedback === 'like' ? 'primary' : ''" @click="sendFeedback(m, 'like')">
                  <el-icon><ThumbsUp /></el-icon>
                </el-button>
                <el-button size="small" text :type="m.feedback === 'dislike' ? 'danger' : ''" @click="sendFeedback(m, 'dislike')">
                  <el-icon><ThumbsDown /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
        </div>
        <div v-if="streaming && !streamText" class="flex justify-start"><el-avatar :size="32" :icon="ChatDotRound" class="mr-3" /><div class="bg-white px-4 py-2 rounded-xl">思考中<span class="dots">...</span></div></div>
      </div>
      <div class="p-4 bg-white border-t">
        <div class="flex gap-2 mb-2">
          <el-select v-model="selectedKB" placeholder="选择知识库（可选）" size="small" clearable class="w-250px" @change="(val: number | null) => selectedKB = val">
            <el-option v-for="kb in kbStore.knowledgeBases" :key="kb.id" :label="kb.name" :value="kb.id" />
          </el-select>
        </div>
        <div class="flex gap-3">
          <el-input v-model="input" type="textarea" :rows="2" placeholder="输入问题... (Enter 发送)" :disabled="streaming" @keydown.enter.exact.prevent="send" class="flex-1" />
          <el-button type="primary" :disabled="!input.trim() || streaming" @click="send">{{ streaming ? '生成中' : '发送' }}</el-button>
          <el-button v-if="streaming" type="danger" plain @click="stop">停止</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UserFilled, ChatDotRound, ThumbsUp, ThumbsDown, Search } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import 'highlight.js/styles/github.css'
import { api } from '@/api'
import { useSSE } from '@/composables/useSSE'
import { useKnowledgeBaseStore } from '@/pinia'

const md = new MarkdownIt({ highlight(s, l) { return `<pre><code class="hljs">${s}</code></pre>` } })
const { isStreaming: streaming, send: _sse, stop: _stop } = useSSE()
const kbStore = useKnowledgeBaseStore()
const convs = ref<any[]>([]); const msgs = ref<any[]>([])
const curId = ref<number | null>(null); const input = ref('')
const selectedKB = ref<number | null>(null); const convSearch = ref('')
const msgBox = ref<HTMLElement>(); const streamText = ref('')

onMounted(() => { loadConvs(); kbStore.fetchAll() })

async function loadConvs() {
  const params: any = {}
  if (convSearch.value) params.keyword = convSearch.value
  const r = await api.get('/chat/', { params }); convs.value = r.data.data.items || []
}
async function newChat() { const r = await api.post('/chat/'); convs.value.unshift(r.data.data); selectConv(r.data.data.id) }

async function selectConv(id: number) {
  curId.value = id; streamText.value = ''
  const r = await api.get(`/chat/${id}/messages`)
  msgs.value = (r.data.data.items || []).map((m: any) => ({ ...m, streaming: false, refs: m.references }))
  await scroll()
}

async function send() {
  const c = input.value.trim(); if (!c || streaming.value) return; input.value = ''; streamText.value = ''
  if (!curId.value) await newChat(); if (!curId.value) return
  msgs.value.push({ id: Date.now(), role: 'user', content: c })
  const am = { id: Date.now() + 1, role: 'assistant', content: '', refs: null, streaming: true }
  msgs.value.push(am)
  await scroll()
  const body: any = { content: c }
  if (selectedKB.value) body.knowledge_base_id = selectedKB.value

  await _sse(`/api/v1/chat/${curId.value}/messages`, body, {
    onContent(d: string) { am.content += d; streamText.value += d; scroll() },
    onReferences(d: any[]) { am.refs = d },
    onDone() { am.streaming = false; loadConvs() },
    onError(e: Error) { am.streaming = false; am.content = am.content || e.message; ElMessage.error(e.message) },
  })
}

async function stop() { _stop(); const last = msgs.value[msgs.value.length - 1]; if (last?.role === 'assistant') { last.streaming = false; if (!last.content) last.content = '（已停止）' } }
async function sendFeedback(m: any, fb: string) {
  try {
    await api.post(`/chat/${curId.value}/messages/${m.id}/feedback`, { feedback: fb })
    m.feedback = m.feedback === fb ? null : fb
  } catch { ElMessage.error('反馈提交失败') }
}
async function scroll() { await nextTick(); msgBox.value && (msgBox.value.scrollTop = msgBox.value.scrollHeight) }
</script>

<style scoped>
.typing { animation: blink 1s infinite; color: #409eff; font-weight: bold; }
@keyframes blink { 0%,50% { opacity:1 } 51%,100% { opacity:0 } }
.dots::after { animation: dots 1.5s infinite; content: ''; }
@keyframes dots { 0% { content:'.' } 33% { content:'..' } 66% { content:'...' } }
</style>
