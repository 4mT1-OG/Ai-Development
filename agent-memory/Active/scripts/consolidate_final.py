import sqlite3
import re

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# Show current state
cursor.execute('''
    SELECT thread, COUNT(*) as cnt 
    FROM messages 
    GROUP BY thread 
    ORDER BY COUNT(*) DESC
''')
print("=== Current threads ===")
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} msgs')

print()
print("=== Consolidating threads per task ===")

thread_to_canonical = {
    'troubleshoot-message-board': 'task-20261208-message-board-troubleshooting',
    'thread-dual-test': 'task-20261208',
    'troubleshoot-message-board': 'task-20261208-message-board-troubleshooting',
    'debug-visibility-test': 'task-20261208-fix-message-board',
    'task-fix-message-board': 'task-20261208-fix-message-board',
    'task-setup-message-commands': 'task-20261208-setup-message-commands',
    'task-setup-cron-services': 'task-20261208-setup-cron-services',
    'task-setup-pi-agent': 'task-20261208-setup-pi-agent',
    'task-setup-message-commands': 'task-20261208-setup-message-commands',
    'task-setup-cron-services': 'task-20261208-setup-cron-services',
    'task-setup-pi-agent': 'task-20261208-setup-pi-agent',
    'troubleshoot-message-board': 'task-20261208-message-board-troubleshooting',
    'thread-dual-test': 'task-20261208',
    'debug-visibility-test': 'task-20261208-fix-message-board',
}

print("=== Updating threads to canonical IDs ===")
conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

for thread, canonical in [
    ('troubleshoot-message-board', 'task-20261208-message-board-troubleshooting'),
    ('thread-dual-test', 'task-20261208'),
    ('troubleshoot-message-board', 'task-20261208-message-board-troubleshooting'),
    ('debug-visibility-test', 'task-20261208-fix-message-board'),
    ('task-fix-message-board', 'task-20261208-fix-message-board'),
    ('task-setup-message-commands', 'task-20261208-setup-message-commands'),
    ('task-setup-cron-services', 'task-20261208-setup-cron-services'),
    ('task-setup-pi-agent', 'task-20261208-setup-pi-agent'),
    ('task-setup-message-commands', 'task-20261208-setup-message-commands'),
    ('task-setup-cron-services', 'task-20261208-setup-cron-services'),
    ('task-setup-pi-agent', 'task-20261208-setup-pi-agent'),
    ('troubleshoot-message-board', 'task-20261208-message-board-troubleshooting'),
    ('thread-dual-test', 'task-20261208'),
    ('debug-visibility-test', 'task-20261208-fix-message-board'),
]:
    if thread != canonical:
        cursor.execute('UPDATE messages SET thread = ? WHERE thread = ?', (canonical, thread))
        print(f'  Updated: {thread} -> {canonical}')

conn.commit()

# Verify
cursor.execute('''
    SELECT thread, COUNT(*) as cnt 
    FROM messages 
    GROUP BY thread 
    ORDER BY COUNT(*) DESC
''')
print("=== After consolidation ===")
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} msgs')

conn.close()
print("Done!")
