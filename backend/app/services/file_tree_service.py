from app.models.task_file import TaskFile


class FileTreeService:
    def build_tree(self, files: list[TaskFile]) -> list[dict]:
        nodes = {}
        roots: list[dict] = []

        sorted_files = sorted(files, key=lambda item: (item.depth, item.sort_index, item.file_name.lower()))
        for file_item in sorted_files:
            nodes[file_item.file_path] = {
                "id": file_item.id,
                "name": file_item.file_name,
                "type": file_item.file_type,
                "path": file_item.file_path,
                "size": file_item.file_size,
                "playable": file_item.playable,
                "selectedAsMain": file_item.selected_as_main,
                "isDir": file_item.is_dir,
                "children": [],
            }

        for file_item in sorted_files:
            node = nodes[file_item.file_path]
            parent_path = file_item.parent_path
            if parent_path and parent_path in nodes:
                nodes[parent_path]["children"].append(node)
            else:
                roots.append(node)

        return roots