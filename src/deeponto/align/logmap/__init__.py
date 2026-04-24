# Copyright 2021 Yuan He. All rights reserved.

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from deeponto.utils import run_jar
import os
import shutil


def run_logmap_repair(
    src_onto_path: str, tgt_onto_path: str, mapping_file_path: str, output_path: str, max_jvm_memory: str = "10g"
):
    """
    Run the repair module of LogMap with `java -jar`.
    The LogMap JAR location can be overridden by setting
    the `DEEPONTO_LOGMAP_JAR` environment variable to an
    absolute path pointing to an alternative JAR. If the
    environment variable is unset, then LogMap v4.0 which
    is bundled with DeepOnto is used.
    """
    # default to the bundled LogMap JAR
    logmap_jar = os.path.join(os.path.dirname(__file__), "logmap-matcher-4.0.jar")

    # LogMap JAR environment override takes precedence
    override_logmap_jar_path = os.environ.get("DEEPONTO_LOGMAP_JAR")
    if override_logmap_jar_path:
        if not os.path.isfile(override_logmap_jar_path):
            raise FileNotFoundError(f"DEEPONTO_LOGMAP_JAR is set to {override_logmap_jar_path!r} but no file exists at that path.")
        # else:
        logmap_jar = override_logmap_jar_path

    # obtain absolute paths
    src_onto_path = os.path.abspath(src_onto_path)
    tgt_onto_path = os.path.abspath(tgt_onto_path)
    mapping_file_path = os.path.abspath(mapping_file_path)
    output_path = os.path.abspath(output_path)

    # ensure that LogMap parameters are discoverable
    bundled_params_path = os.path.join(os.path.dirname(__file__), "parameters.txt")
    if not os.path.isfile(bundled_params_path):
        raise FileNotFoundError(f"Bundled LogMap parameters.txt not found at {bundled_params_path!r}.")
    # else:
    os.makedirs(output_path, exist_ok=True)
    shutil.copy(bundled_params_path, os.path.join(output_path, "parameters.txt"))


    # run jar command
    print(f"Run the repair module of LogMap from {logmap_jar}.")
    repair_command = (
        f"java -Xms500m -Xmx{max_jvm_memory} --add-opens java.base/java.lang=ALL-UNNAMED -DentityExpansionLimit=100000000 -jar {logmap_jar} DEBUGGER "
        + f"file:{src_onto_path} file:{tgt_onto_path} TXT {mapping_file_path}"
        + f" {output_path} false false"
    )
    print(f"The jar command is:\n{repair_command}.")
    run_jar(repair_command, cwd=output_path)
