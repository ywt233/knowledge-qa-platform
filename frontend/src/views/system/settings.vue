<template>
  <div class="system-settings p-6">
    <h2 class="text-xl font-bold mb-6">系统设置</h2>
    <el-card>
      <el-form label-width="120px">
        <el-form-item label="系统名称">
          <el-input value="知识库问答平台" />
        </el-form-item>
        <el-form-item label="默认模型">
          <el-select value="deepseek-chat">
            <el-option label="DeepSeek-V3" value="deepseek-chat" />
            <el-option label="Qwen3-235B" value="qwen3-235b" />
          </el-select>
        </el-form-item>
        <el-form-item label="切片大小">
          <el-input-number :min="100" :max="2000" :step="50" :value="500" />
        </el-form-item>
        <el-form-item label="检索数量">
          <el-input-number :min="1" :max="50" :value="10" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary">保存</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>
