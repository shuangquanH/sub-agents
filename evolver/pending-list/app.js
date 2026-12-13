/**
 * 待定列表 —— 纯前端待定项管理。
 * 数据持久化到 localStorage，无外部依赖。
 */
(function () {
  'use strict';

  const STORAGE_KEY = 'pending-list.items.v1';
  const VALID_FILTERS = ['all', 'pending', 'done'];

  /** 待定项数据模型 */
  class PendingItem {
    constructor({ id, text, done = false, createdAt = Date.now() }) {
      this.id = id;
      this.text = text;
      this.done = done;
      this.createdAt = createdAt;
    }

    static create(text) {
      const id =
        typeof crypto !== 'undefined' && crypto.randomUUID
          ? crypto.randomUUID()
          : `item-${Date.now()}-${Math.random().toString(16).slice(2)}`;
      return new PendingItem({ id, text });
    }

    static fromPlain(obj) {
      if (!obj || typeof obj.text !== 'string' || !obj.text.trim()) return null;
      return new PendingItem({
        id: String(obj.id || PendingItem.create(obj.text).id),
        text: obj.text.trim(),
        done: Boolean(obj.done),
        createdAt: Number(obj.createdAt) || Date.now(),
      });
    }

    toPlain() {
      return {
        id: this.id,
        text: this.text,
        done: this.done,
        createdAt: this.createdAt,
      };
    }
  }

  /** localStorage 读写封装 */
  class Store {
    constructor(key) {
      this.key = key;
    }

    load() {
      try {
        const raw = localStorage.getItem(this.key);
        const parsed = raw ? JSON.parse(raw) : [];
        if (!Array.isArray(parsed)) return [];
        return parsed
          .map(PendingItem.fromPlain)
          .filter((item) => item !== null);
      } catch (error) {
        console.warn('读取待定项失败，将从空列表开始。', error);
        return [];
      }
    }

    save(items) {
      try {
        localStorage.setItem(
          this.key,
          JSON.stringify(items.map((item) => item.toPlain()))
        );
      } catch (error) {
        console.warn('保存待定项失败，本次变更仅保留在内存中。', error);
      }
    }
  }

  /** 页面控制器 */
  class App {
    constructor() {
      this.store = new Store(STORAGE_KEY);
      this.items = this.store.load();
      this.filter = 'all';

      this.dom = {
        composer: document.getElementById('composer'),
        input: document.getElementById('composer-input'),
        list: document.getElementById('list'),
        filters: document.getElementById('filters'),
        clearDone: document.getElementById('clear-done'),
        empty: document.getElementById('empty'),
        emptyText: document.getElementById('empty-text'),
        statPending: document.getElementById('stat-pending'),
        statDone: document.getElementById('stat-done'),
      };

      this.bindEvents();
      this.render();
    }

    bindEvents() {
      this.dom.composer.addEventListener('submit', (event) => {
        event.preventDefault();
        this.addItem(this.dom.input.value);
        this.dom.input.value = '';
        this.dom.input.focus();
      });

      this.dom.filters.addEventListener('click', (event) => {
        const button = event.target.closest('[data-filter]');
        if (!button) return;
        this.setFilter(button.dataset.filter);
      });

      this.dom.clearDone.addEventListener('click', () => this.clearDone());

      this.dom.list.addEventListener('click', (event) => {
        const row = event.target.closest('[data-id]');
        if (!row) return;
        if (event.target.closest('.item__check')) this.toggleItem(row.dataset.id);
        else if (event.target.closest('.item__delete')) this.removeItem(row.dataset.id);
      });
    }

    addItem(text) {
      const value = String(text || '').trim();
      if (!value) return;
      this.items.unshift(PendingItem.create(value));
      this.store.save(this.items);
      this.render();
    }

    toggleItem(id) {
      const item = this.items.find((entry) => entry.id === id);
      if (!item) return;
      item.done = !item.done;
      this.store.save(this.items);
      this.render();
    }

    removeItem(id) {
      this.items = this.items.filter((entry) => entry.id !== id);
      this.store.save(this.items);
      this.render();
    }

    clearDone() {
      this.items = this.items.filter((entry) => !entry.done);
      this.store.save(this.items);
      this.render();
    }

    setFilter(filter) {
      if (!VALID_FILTERS.includes(filter)) return;
      this.filter = filter;
      this.dom.filters.querySelectorAll('[data-filter]').forEach((button) => {
        const active = button.dataset.filter === filter;
        button.classList.toggle('is-active', active);
        // 与视觉 is-active 同步无障碍状态，读屏用户可听到当前筛选是否被按下。
        button.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      this.render();
    }

    visibleItems() {
      if (this.filter === 'pending') return this.items.filter((item) => !item.done);
      if (this.filter === 'done') return this.items.filter((item) => item.done);
      return this.items;
    }

    render() {
      const doneCount = this.items.filter((item) => item.done).length;
      const pendingCount = this.items.length - doneCount;

      this.dom.statPending.textContent = String(pendingCount);
      this.dom.statDone.textContent = String(doneCount);

      const visible = this.visibleItems();
      this.dom.empty.hidden = visible.length > 0;
      this.dom.emptyText.textContent =
        this.filter === 'done'
          ? '还没有已完成的事项。'
          : this.filter === 'pending'
          ? '没有待定项，全部完成啦。'
          : '还没有待定项，在上面添加一个吧。';

      // 整表替换会销毁当前聚焦的控件节点。先记下焦点目标，绘制后还原，
      // 避免键盘用户勾选/删除一次后焦点掉回 <body>、必须从头 Tab。
      const focusTarget = this.captureFocus();

      const fragment = document.createDocumentFragment();
      visible.forEach((item) => fragment.appendChild(this.createItemNode(item)));
      this.dom.list.replaceChildren(fragment);

      this.restoreFocus(focusTarget);
    }

    /** 记录列表内当前聚焦控件：所在条目 id + 控件类名；焦点不在列表则返回 null。 */
    captureFocus() {
      const active = document.activeElement;
      if (!active || !this.dom.list.contains(active)) return null;
      const row = active.closest('[data-id]');
      if (!row) return null;
      const control = active.classList.contains('item__check')
        ? 'item__check'
        : active.classList.contains('item__delete')
        ? 'item__delete'
        : null;
      return control ? { id: row.dataset.id, control } : null;
    }

    /** 把焦点还原到重绘后同条目、同控件；条目已消失则保持默认行为，不强抢焦点。 */
    restoreFocus(target) {
      if (!target) return;
      // 用遍历而非 CSS.escape 选择器，避免依赖较新的浏览器 API。
      for (const row of this.dom.list.querySelectorAll('[data-id]')) {
        if (row.dataset.id === target.id) {
          const control = row.querySelector('.' + target.control);
          if (control) control.focus();
          return;
        }
      }
    }

    createItemNode(item) {
      const row = document.createElement('li');
      row.className = 'item' + (item.done ? ' is-done' : '');
      row.dataset.id = item.id;

      const check = document.createElement('button');
      check.type = 'button';
      check.className = 'item__check';
      // 用稳定的 checkbox 语义表达“是否完成”，而非只在两个动作标签间切换：
      // 读屏用户能听到“复选框 已选中/未选中”，并带上条目内容以区分同名项。
      check.setAttribute('role', 'checkbox');
      check.setAttribute('aria-checked', item.done ? 'true' : 'false');
      check.setAttribute(
        'aria-label',
        (item.done ? '标记为待定：' : '标记为已完成：') + item.text
      );
      check.textContent = '✓';

      const title = document.createElement('span');
      title.className = 'item__title';
      title.textContent = item.text;

      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'item__delete';
      remove.textContent = '×';
      remove.setAttribute('aria-label', '删除该待定项');

      row.append(check, title, remove);
      return row;
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new App());
  } else {
    new App();
  }
})();
