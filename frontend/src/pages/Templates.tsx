import { useEffect, useState } from 'react';
import { Row, Col, Button, Tag, message } from 'antd';
import { CopyOutlined, EditOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import type { TemplateItem, Strategy } from '../types';

export default function Templates() {
  const [templates, setTemplates] = useState<TemplateItem[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    api.get<TemplateItem[]>('/templates')
      .then(({ data }) => setTemplates(data))
      .catch(() => message.error('加载模板失败'));
  }, []);

  const handleUseTemplate = async (tpl: TemplateItem) => {
    try {
      const { data } = await api.post<Strategy>('/strategies/', {
        name: `${tpl.name} - 副本`,
        description: tpl.description,
        code: tpl.code,
      });
      message.success('已从模板创建策略');
      navigate(`/editor/${data.id}`);
    } catch {
      message.error('创建失败');
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>策略模板市场</h2>
      </div>
      <Row gutter={[16, 16]}>
        {templates.map((tpl) => (
          <Col span={8} key={tpl.id}>
            <div className="template-card">
              <div style={{ marginBottom: 12 }}>
                <Tag color="blue">{tpl.category}</Tag>
              </div>
              <h3 style={{ fontSize: 18, marginBottom: 8, color: '#e0e0e0' }}>{tpl.name}</h3>
              <p style={{ color: '#888', marginBottom: 16, minHeight: 44 }}>{tpl.description}</p>
              <pre style={{
                background: '#0d0f18',
                padding: 12,
                borderRadius: 6,
                fontSize: 12,
                color: '#8be9fd',
                maxHeight: 160,
                overflow: 'auto',
                marginBottom: 16,
              }}>
                {tpl.code.slice(0, 300)}{tpl.code.length > 300 ? '...' : ''}
              </pre>
              <div style={{ display: 'flex', gap: 8 }}>
                <Button
                  type="primary"
                  icon={<CopyOutlined />}
                  onClick={() => handleUseTemplate(tpl)}
                >
                  使用模板
                </Button>
                <Button
                  icon={<EditOutlined />}
                  onClick={() => handleUseTemplate(tpl)}
                >
                  自定义修改
                </Button>
              </div>
            </div>
          </Col>
        ))}
      </Row>
    </div>
  );
}
