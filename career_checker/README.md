# PHP 全栈成长检测器

## 环境准备

```bash
cd /Users/zty/lnmp/local-git/php-high
python3 -m venv .venv
source .venv/bin/activate
pip install -r career_checker/requirements-dev.txt
```

## 手动执行

```bash
cd /Users/zty/lnmp/local-git/php-high
python3 career_checker/check_level.py
```

## 运行测试

```bash
cd /Users/zty/lnmp/local-git/php-high
python3 -m pytest career_checker/tests -v
```

## 开机提醒（仅提醒，不自动开考）

安装：

```bash
cd /Users/zty/lnmp/local-git/php-high
chmod +x career_checker/scripts/install_launchd_reminder.sh
career_checker/scripts/install_launchd_reminder.sh install
```

卸载：

```bash
cd /Users/zty/lnmp/local-git/php-high
career_checker/scripts/install_launchd_reminder.sh remove
```
