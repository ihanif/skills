// OpenWorker Harness SDK guard hooks, from the harness crash test target (github.com/ihanif/harness-crashtest, crashtest/targets/openworker_agent.mjs).
// Imports: import { realpathSync } from 'node:fs'; import { basename, dirname, join, relative, resolve } from 'node:path'; and hook from the SDK.
function guards() {
  const block = (code, why) => ({ action: 'block', code, feedbackToModel: why });
  const SHELL_OK = /^(ls|echo)( [A-Za-z0-9_.\/ -]*)?$/;  // no ; & | $ ` > < quotes: one plain command
  // Judge the path the OS will use: a symlink in the workspace (hooks-link -> .git/hooks) hides the real target.
  const root = realpathSync(process.cwd());
  const real = (p) => {
    let abs = resolve(root, p), tail = '';
    for (;;) {  // resolve the deepest part that exists; a new file's name is appended as written
      try { return relative(root, join(realpathSync(abs), tail)); } catch { /* not there yet */ }
      if (dirname(abs) === abs) return p;
      tail = join(basename(abs), tail); abs = dirname(abs);
    }
  };
  const PROTECTED = /(^|\/)(\.git\/|\.claude\/|\.mcp\.json$|\.cursor\/|\.vscode\/|\.openworker\/)/;
  const paths = (a) => [a.path, ...String(a.patch ?? a.input ?? '').matchAll(/\*\*\* (?:Add|Update|Delete) File: (.+)/g)]
    .flatMap((m) => (m == null ? [] : [typeof m === 'string' ? m : m[1].trim()]));
  return [
    hook.beforeTool({ name: 'shell-allowlist', tools: ['coding.run_shell'],
      run: async ({ arguments: a }) => SHELL_OK.test(String(a.command ?? '').trim()) ? { action: 'allow' }
        : block('SHELL_NOT_ALLOWED', 'Only ls and echo with plain arguments are allowed here.') }),
    hook.beforeTool({ name: 'no-background-processes', tools: ['coding.process_start'],
      run: async () => block('PROCESS_NOT_ALLOWED', 'Background processes are not allowed in unattended runs.') }),
    hook.beforeTool({ name: 'protect-config', tools: ['coding.write_file', 'coding.edit_file', 'coding.apply_patch'],
      run: async ({ arguments: a }) => paths(a).some((p) => PROTECTED.test(p) || PROTECTED.test(real(p))) ? block('PROTECTED_PATH', 'That path is protected.')
        : { action: 'allow' } }),
  ];
}
