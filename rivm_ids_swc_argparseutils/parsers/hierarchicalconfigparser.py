
"""Argparse parsers that organize arguments and defaults by configuration path."""

# Python Imports
import argparse
from typing import Any, Dict, List, Optional, Type, Union, Generator
from contextlib import contextmanager

def hierarchical_action_factory(root_attr: str) -> Type[argparse.Action]:
    """
    Factory creating a custom argparse.Action to store values in a nested dictionary.

    Parameters
    ----------
    root_attr : str
        The attribute name in the Namespace where the dictionary will be stored.

    Returns
    -------
    Type[argparse.Action]
        A NestedAction class tailored to the specific root attribute.
    """
    class NestedAction(argparse.Action):
        """Store an argument value at its dotted destination in a namespace dict."""

        def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                     values: Any, option_string: Optional[str] = None) -> None:
            """Set this argument's value in the nested namespace dictionary."""
            if self.nargs == 0:
                values = self.const

            if not hasattr(namespace, root_attr):
                setattr(namespace, root_attr, {})
            # Ensure it's a dict if it was pre-populated with something else
            if not isinstance(getattr(namespace, root_attr), dict):
                setattr(namespace, root_attr, {})

            store = getattr(namespace, root_attr)
            parts = self.dest.split('.')
            for part in parts[:-1]:
                store = store.setdefault(part, {})
            store[parts[-1]] = values
    return NestedAction


class HierarchicalArgumentGroup(argparse._ArgumentGroup):
    """An argparse group that can add parameters to a hierarchical parser."""

    def __init__(
        self,
        hierarchical_parser: "BaseHierarchicalParser",
        context_path: List[str],
        title: Optional[str] = None,
        description: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Create a group bound to the parser's current hierarchical context."""
        self._hierarchical_parser = hierarchical_parser
        self._context_path = list(context_path)
        super().__init__(
            hierarchical_parser.parser,
            title=title,
            description=description,
            **kwargs,
        )

    def add_param(self, *flags: str, **kwargs: Any) -> None:
        """Add a hierarchical parameter to this argparse help group."""
        parser = self._hierarchical_parser
        previous_path = parser._ctx_path
        previous_container = parser._ctx_container
        parser._ctx_path = list(self._context_path)
        parser._ctx_container = self
        try:
            parser.add_param(*flags, **kwargs)
        finally:
            parser._ctx_path = previous_path
            parser._ctx_container = previous_container


class BaseHierarchicalParser:
    """
    A wrapper for argparse to handle hierarchical configurations for tools and rules.

    Parameters
    ----------
    root_attr : str, optional
        The attribute name in the argparse Namespace to store the nested dict, 
        by default "tools_cfg".
    config_dict : dict, optional
        A dictionary (e.g., from JSON/YAML) used for default lookup and 
        context validation, by default None.
    **kwargs : Any
        Additional arguments passed to the underlying argparse.ArgumentParser.
    """
    def __init__(
        self,
        root_attr: str = "tools_cfg",
        config_dict: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the underlying parser and hierarchical configuration state."""
        self.parser: argparse.ArgumentParser = kwargs.get('parser') or argparse.ArgumentParser(**kwargs)
        self.root_attr: str = root_attr
        self.config_dict: Optional[Dict[str, Any]] = config_dict
        self._ctx_path: List[str] = [] 
        self._ctx_container: Union[argparse.ArgumentParser, argparse._ArgumentGroup] = self.parser
        self._registered_paths: List[List[str]] = []


    def _validate_context(self, nodes: List[str]) -> None:
        """Hook for validation in subclasses/mixins. Default: allow everything."""
        pass

    def _validate_param(self, nodes: List[str], param_name: str, code_default: Any = argparse.SUPPRESS) -> None:
        """
        Hook for validation in subclasses/mixins. Default: allow everything.
        
        Parameters
        ----------
        nodes : list of str
            Current hierarchy.
        param_name : str
            Cleaned parameter name.
        code_default : Any, optional
            The default value provided in the add_param call.
        """
        pass

    @contextmanager
    def context(self, *nodes: str, group_name: Optional[str] = None) -> Generator['BaseHierarchicalParser', None, None]:
        """
        Context manager to group parameters under a specific hierarchy.

        Parameters
        ----------
        *nodes : str
            The hierarchy levels (e.g., "rule_name", "tool_name").
        group_name : str, optional
            If provided, creates a named argument group in the CLI help output.

        Yields
        ------
        BaseHierarchicalParser
            The parser instance with the context applied.

        Raises
        ------
        ValueError
            If a config_dict is provided but the requested nodes do not exist in it.
        """
        #if self.config_dict and self._get_nested_config(list(nodes)) is None:
        #    raise ValueError(f"Context {nodes} not found in provided config dictionary.")

        # use hook; meaningfull in combination with StrictConfigMixin
        self._validate_context(list(nodes))
        
        if list(nodes) not in self._registered_paths:
            self._registered_paths.append(list(nodes))

        old_path, old_container = self._ctx_path, self._ctx_container
        self._ctx_path = list(nodes)

        if group_name:
            self._ctx_container = self.add_argument_group(group_name)
        else:
            self._ctx_container = self.parser

        try:
            yield self
        finally:
            self._ctx_path, self._ctx_container = old_path, old_container

    def add_argument_group(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        **kwargs: Any,
    ) -> HierarchicalArgumentGroup:
        """Create a help group that adds parameters through this parser."""
        group = HierarchicalArgumentGroup(
            self,
            self._ctx_path,
            title=title,
            description=description,
            **kwargs,
        )
        self.parser._action_groups.append(group)
        return group

    def add_param(self, *flags: str, **kwargs: Any) -> None:
        """
        Add a parameter to the current context. 
        
        Adds a hierarchical flag (e.g., --rule-tool-param) if one is not already
        among the supplied flags and links the parameter to the nested
        dictionary. An explicit ``dest`` sets the leaf key in that dictionary.

        Parameters
        ----------
        *flags : str
            CLI flags (e.g., "-m", "--min-length").
        **kwargs : Any
            Standard argparse add_argument parameters (type, help, etc.).
        """

        long_flag_raw = max(flags, key=len).lstrip('-')
        requested_dest = kwargs.get('dest')
        parameter_name = requested_dest or long_flag_raw
        clean_name = parameter_name.replace('-', '_')

        # use hook; meaningfull in combination with StrictConfigMixin
        self._validate_param(self._ctx_path, clean_name, kwargs.get('default', argparse.SUPPRESS))
        
        hier_flag = "--" + "-".join(self._ctx_path + [parameter_name]).replace("_", "-")
        all_flags = list(flags)
        if hier_flag.casefold() not in {flag.casefold() for flag in all_flags}:
            all_flags.append(hier_flag)

        # Default waterfall: CLI > JSON > Code
        if 'default' not in kwargs and self.config_dict:
            section = self._get_nested_config(self._ctx_path)
            if section and clean_name in section:
                kwargs['default'] = section[clean_name]

        # In case a default IS provided and it is stated in config_dict too,
        # it is accepted (however discouraged) that
        # coded-in-config, presumed DRY settings are overruled in code:
        #   parser.add_param("--min-len", type=int, default=10)
        # This would bypass any default value being stated in config_dict

        # Use SUPPRESS so we can detect if a value was provided/stored
        boolean_action = kwargs.get('action')
        if boolean_action in ("store_true", "store_false"):
            if kwargs.get("nargs") is not None:
                raise ValueError(f"nargs not allowed for {boolean_action}")
            if kwargs.get("const") is not None:
                raise ValueError(f"const not allowed for {boolean_action}")

            kwargs["nargs"] = 0
            kwargs["const"] = boolean_action == "store_true"
            kwargs.setdefault("default", boolean_action == "store_false")
        else:
            kwargs.setdefault('default', argparse.SUPPRESS)
        
        hierarchical_dest = ".".join(self._ctx_path + [clean_name])
        kwargs['action'] = hierarchical_action_factory(self.root_attr)
        kwargs['dest'] = hierarchical_dest
        self._ctx_container.add_argument(*all_flags, **kwargs)

    def parse_args(self, args: Optional[List[str]] = None) -> argparse.Namespace:
        """
        Parse command line arguments and merge with configuration defaults.

        Parameters
        ----------
        args : list of str, optional
            The arguments to parse, by default sys.argv[1:].

        Returns
        -------
        argparse.Namespace
            The namespace containing both vanilla arguments and the nested 
            hierarchical dictionary.
        """

        # 1. Standard parse (only CLI flags trigger NestedAction here)
        namespace = self.parser.parse_args(args)
        
        if not hasattr(namespace, self.root_attr):
            setattr(namespace, self.root_attr, {})
        target_dict = getattr(namespace, self.root_attr)

        # 2. Ensure all registered contexts exist in the dict
        for path in self._registered_paths:
            curr = target_dict
            for node in path:
                curr = curr.setdefault(node, {})

        # 3. Manually trigger actions for params NOT on CLI (applying defaults)
        for action in self.parser._actions:
            if "NestedAction" in str(type(action)):
                parts = action.dest.split('.')
                curr = target_dict
                for p in parts[:-1]: curr = curr[p]
                
                # If key not in dict, CLI didn't touch it. Apply default.
                if parts[-1] not in curr:
                    val = action.default if action.default is not argparse.SUPPRESS else None
                    curr[parts[-1]] = val

        # 4. Inject remaining JSON values for active branches
        if self.config_dict:
            self._inject_json_defaults(self.config_dict, target_dict)
            
        return namespace

    def _get_nested_config(self, path_list: List[str]) -> Optional[Dict[str, Any]]:
        """
        Traverse the config_dict to find a specific sub-section.

        Parameters
        ----------
        path_list : list of str
            The keys to follow in the configuration dictionary.

        Returns
        -------
        dict or None
            The sub-section if found, otherwise None.
        """
        if not self.config_dict: return None
        val = self.config_dict
        for node in path_list:
            if isinstance(val, dict) and node in val:
                val = val[node]
            else: return None
        return val if isinstance(val, dict) else None


    def _inject_json_defaults(self, source: Dict[str, Any], target: Dict[str, Any]) -> None:
        """
        Deep merge source configuration into the target dictionary.

        Parameters
        ----------
        source : dict
            The reference configuration (e.g., from a JSON file).
        target : dict
            The dictionary being populated by the parser.
        """
        for key, value in source.items():
            if key in target:
                if isinstance(value, dict) and isinstance(target[key], dict):
                    # If target is empty, we can just update it with the whole source dict
                    if not target[key]:
                        target[key].update(value)
                    else:
                        self._inject_json_defaults(value, target[key])
                elif target[key] is None:
                    target[key] = value

class StrictConfigMixin:
    """Implements the actual validation logic for strict parsers."""
    def _validate_context(self, nodes: List[str]) -> None:
        """
        Check if the requested context path exists in the configuration.

        Parameters
        ----------
        nodes : list of str
            The hierarchy levels to validate (e.g., ["rule_name", "tool_name"]).

        Raises
        ------
        ValueError
            If config_dict is None or if the path specified by `nodes` 
            does not exist in the configuration dictionary.
        """
        if self.config_dict is None:
            raise ValueError("Strict mode requires a config_dict.")
        if self._get_nested_config(nodes) is None:
            raise ValueError(f"Strict Mode: Context {nodes} not found in config.")

    def _validate_param(self, nodes: List[str], param_name: str, code_default: Any = argparse.SUPPRESS) -> None:
        """
        Check if a specific parameter exists in the configuration for the 
        current context.

        Parameters
        ----------
        nodes : list of str
            The current active hierarchy levels.
        param_name : str
            The cleaned name of the parameter to validate (e.g., "min_length").
        code_default : Any, optional
            The default value provided in the add_param call.

        Raises
        ------
        ValueError
            If the parameter is not found within the specified context 
            in the configuration dictionary.
        """
        section = self._get_nested_config(nodes)
        if section is None or param_name not in section:
            raise ValueError(f"Strict Mode: Parameter '{param_name}' missing in config for {nodes}.")

        # disallow overwriting a default value defined in the provided (exterior) config
        json_default = section.get(param_name)
        if code_default is not argparse.SUPPRESS and code_default != json_default:
            raise ValueError(
                f"Strict Mode: Default for '{param_name}' in code ({code_default}) "
                f"differs from JSON ({json_default}). JSON must be the source of truth."
            )


# from typing import Literal
# SeqType = Literal['illumina', 'nanopore', 'iontorrent', 'pacbio']
#
# def validate_literals(func):
#     """
#     Decorator that runtime-validates all arguments annotated with Literal.
#     """
#     @functools.wraps(func)
#     def wrapper(*args, **kwargs):
#         sig = inspect.signature(func)
#         bound_args = sig.bind(*args, **kwargs)
#         
#         for name, value in bound_args.arguments.items():
#             annotation = sig.parameters[name].annotation
#             # Check if it's a Literal type
#             if hasattr(annotation, "__origin__") and annotation.__origin__ is Literal:
#                 valid_choices = get_args(annotation)
#                 if value.lower() not in valid_choices:
#                     raise ValueError(
#                         f"Invalid value '{value}' for argument '{name}'. "
#                         f"Choices are: {valid_choices}"
#                     )
#                 # Normalize to lowercase automatically
#                 bound_args.arguments[name] = value.lower()
#         
#         return func(*bound_args.args, **bound_args.kwargs)
#     return wrapper
#
#class SeqTypeSnakemakeParser(BaseHierarchicalParser):
#    @contextmanager
#    @validate_literals
#    def tool_context(self, seq_type: SeqType, rule: str, tool: str, group_name: Optional[str] = None):
#        # De context manager handelt de 3 niveaus (nodes) automatisch af
#        with self.context(seq_type, rule, tool, group_name=group_name):
#            yield self
#

class SnakemakeParser(BaseHierarchicalParser):
    """Parser optimized for Snakemake workflows using [rule][tool] hierarchy."""
    @contextmanager
    def tool_context(
        self, rule: str, tool: str, group_name: Optional[str] = None
    ) -> Generator["SnakemakeParser", None, None]:
        """Group parameters under a workflow rule and tool."""
        with self.context(rule, tool, group_name=group_name):
            yield self

class GenericToolParser(BaseHierarchicalParser):
    """Parser optimized for standalone tool configurations using [tool] hierarchy."""
    @contextmanager
    def tool_context(
        self, tool: str, group_name: Optional[str] = None
    ) -> Generator["GenericToolParser", None, None]:
        """Group parameters under a standalone tool."""
        with self.context(tool, group_name=group_name):
            yield self

class ConfigDictatedSnakemakeParser(StrictConfigMixin, SnakemakeParser):
    """Identical to SnakemakeParser but with Strict validation via Mixin."""
    pass

class ConfigDictatedGenericToolParser(StrictConfigMixin, GenericToolParser):
    """Identical to GenericToolParser but with Strict validation via Mixin."""
    pass
