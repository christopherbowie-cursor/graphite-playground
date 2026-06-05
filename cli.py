import sys
from config import APP_NAME, VERSION, PRIORITIES, ALL_STATES
from models import Task
from storage import TaskStore
from utils import format_task_line, colorize, validate_filters, format_duration, truncate


def print_header():
    print(colorize(f"\n  {APP_NAME} v{VERSION} [label-repro stack-3]", "bold"))
    print(colorize("  " + "=" * 30, "dim"))


def cmd_add(store, args):
    if not args:
        print("Usage: add <title> [--priority <p>] [--tags <t1,t2>] [--desc <description>]")
        return

    title_parts = []
    priority = "medium"
    tags = []
    description = ""

    i = 0
    while i < len(args):
        if args[i] == "--priority" and i + 1 < len(args):
            priority = args[i + 1]
            i += 2
        elif args[i] == "--tags" and i + 1 < len(args):
            tags = [t.strip() for t in args[i + 1].split(",")]
            i += 2
        elif args[i] == "--desc" and i + 1 < len(args):
            description = args[i + 1]
            i += 2
        else:
            title_parts.append(args[i])
            i += 1

    title = " ".join(title_parts)
    if not title:
        print("Error: title is required")
        return

    task = Task(title, description=description, priority=priority, tags=tags)
    task = store.add(task)
    print(f"Created task #{task.id}: {task.title}")


def cmd_list(store, args):
    filters = {}
    i = 0
    while i < len(args):
        if args[i] == "--state" and i + 1 < len(args):
            filters["state"] = args[i + 1]
            i += 2
        elif args[i] == "--priority" and i + 1 < len(args):
            filters["priority"] = args[i + 1]
            i += 2
        elif args[i] == "--tag" and i + 1 < len(args):
            filters["tag"] = args[i + 1]
            i += 2
        elif args[i] == "--search" and i + 1 < len(args):
            filters["search"] = args[i + 1]
            i += 2
        else:
            i += 1

    errors = validate_filters(filters)
    if errors:
        for e in errors:
            print(f"Error: {e}")
        return

    tasks = store.list_all(filters)
    if not tasks:
        print("No tasks found.")
        return

    print_header()
    for task in tasks:
        print(f"  {format_task_line(task)}")
    print(f"\n  {colorize(f'{len(tasks)} task(s)', 'dim')}\n")


def cmd_show(store, args):
    if not args:
        print("Usage: show <task_id>")
        return
    try:
        task_id = int(args[0])
    except ValueError:
        print("Error: task_id must be a number")
        return

    task = store.get(task_id)
    if not task:
        print(f"Task #{task_id} not found")
        return

    print(f"\n  {colorize(f'Task #{task.id}', 'bold')}")
    print(f"  Title:       {task.title}")
    print(f"  Description: {task.description or '(none)'}")
    print(f"  State:       {task.state}")
    print(f"  Priority:    {task.priority}")
    print(f"  Tags:        {', '.join(task.tags) if task.tags else '(none)'}")
    print(f"  Created:     {task.created_at} ({format_duration(task.created_at)} ago)")
    print(f"  Updated:     {task.updated_at}")
    if task.completed_at:
        print(f"  Completed:   {task.completed_at}")
    print()


def cmd_update(store, args):
    if len(args) < 2:
        print("Usage: update <task_id> <new_state>")
        return
    try:
        task_id = int(args[0])
    except ValueError:
        print("Error: task_id must be a number")
        return

    task = store.get(task_id)
    if not task:
        print(f"Task #{task_id} not found")
        return

    new_state = args[1]
    try:
        task.transition(new_state)
        store.update(task)
        print(f"Task #{task_id} -> {new_state}")
    except ValueError as e:
        print(f"Error: {e}")


def cmd_delete(store, args):
    if not args:
        print("Usage: delete <task_id>")
        return
    try:
        task_id = int(args[0])
    except ValueError:
        print("Error: task_id must be a number")
        return

    try:
        store.delete(task_id)
        print(f"Deleted task #{task_id}")
    except KeyError as e:
        print(f"Error: {e}")


def cmd_stats(store, args):
    stats = store.stats()
    print_header()
    print(f"  Total tasks: {stats['total']}")
    print(f"\n  By state:")
    for state, count in sorted(stats["by_state"].items()):
        print(f"    {state}: {count}")
    print(f"\n  By priority:")
    for priority, count in sorted(stats["by_priority"].items()):
        print(f"    {priority}: {count}")
    print()


def cmd_tag(store, args):
    if len(args) < 3:
        print("Usage: tag <add|remove> <task_id> <tag>")
        return
    action = args[0]
    try:
        task_id = int(args[1])
    except ValueError:
        print("Error: task_id must be a number")
        return
    tag = args[2]

    task = store.get(task_id)
    if not task:
        print(f"Task #{task_id} not found")
        return

    if action == "add":
        task.add_tag(tag)
        store.update(task)
        print(f"Added tag '{tag}' to task #{task_id}")
    elif action == "remove":
        task.remove_tag(tag)
        store.update(task)
        print(f"Removed tag '{tag}' from task #{task_id}")
    else:
        print(f"Unknown tag action: {action}")


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "ls": cmd_list,
    "show": cmd_show,
    "update": cmd_update,
    "delete": cmd_delete,
    "rm": cmd_delete,
    "stats": cmd_stats,
    "tag": cmd_tag,
}


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {APP_NAME} <command> [args]")
        print(f"Commands: {', '.join(COMMANDS.keys())}")
        return

    command = sys.argv[1]
    args = sys.argv[2:]

    if command in ("--version", "-v"):
        print(f"{APP_NAME} {VERSION}")
        return

    if command not in COMMANDS:
        print(f"Unknown command: {command}")
        print(f"Available: {', '.join(COMMANDS.keys())}")
        return

    store = TaskStore()
    COMMANDS[command](store, args)


if __name__ == "__main__":
    main()
