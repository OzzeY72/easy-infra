import grapesjs, { Editor } from "grapesjs";
import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";
// @ts-ignore — no bundled types for the preset plugin
import grapesjsPresetWebpage from "grapesjs-preset-webpage";
// @ts-ignore
import grapesjsBlocksBasic from "grapesjs-blocks-basic";
import "grapesjs/dist/css/grapes.min.css";

export interface GrapesEditorHandle {
  getProjectData: () => object;
  getHtml: () => string;
  getCss: () => string;
  setContent: (html: string, css: string) => void;
}

interface Props {
  initialData?: object | null;
}

/**
 * Thin React wrapper around GrapesJS.
 * Exposes getProjectData / getHtml / getCss via a forwarded ref.
 */
const GrapesEditor = forwardRef<GrapesEditorHandle, Props>(({ initialData }, ref) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const editorRef = useRef<Editor | null>(null);

  useImperativeHandle(ref, () => ({
    getProjectData: () => editorRef.current?.getProjectData() ?? {},
    getHtml: () => editorRef.current?.getHtml() ?? "",
    getCss: () => editorRef.current?.getCss({ avoidProtected: true }) ?? "",
    setContent: (html: string, css: string) => {
      const ed = editorRef.current;
      if (!ed) return;
      ed.setComponents(html);
      ed.setStyle(css);
    },
  }));

  useEffect(() => {
    if (!containerRef.current) return;

    const editor = grapesjs.init({
      container: containerRef.current,
      height: "100%",
      width: "100%",
      storageManager: false,
      plugins: [grapesjsPresetWebpage, grapesjsBlocksBasic],
      pluginsOpts: {
        [grapesjsPresetWebpage as unknown as string]: {},
        [grapesjsBlocksBasic as unknown as string]: {},
      },
    });

    if (initialData && Object.keys(initialData).length > 0) {
      editor.loadProjectData(initialData as Parameters<typeof editor.loadProjectData>[0]);
    }

    editorRef.current = editor;

    return () => {
      editor.destroy();
      editorRef.current = null;
    };
  }, []); // intentionally empty — GrapesJS is initialised once

  return (
    <div
      ref={containerRef}
      style={{ height: "100%", width: "100%" }}
    />
  );
});

GrapesEditor.displayName = "GrapesEditor";
export default GrapesEditor;
